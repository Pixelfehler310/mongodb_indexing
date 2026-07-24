from __future__ import annotations

from dataclasses import asdict, dataclass
import csv
import json
from pathlib import Path
from statistics import median
from typing import Any

from mongodb_indexing_lab.benchmark.artifacts import read_json
from mongodb_indexing_lab.benchmark.metrics import (
    IndexObservation,
    MetricRow,
    build_summary_rows,
)


@dataclass(frozen=True, slots=True)
class HypothesisAssessment:
    hypothesis_id: str
    title: str
    status: str
    evidence: str


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    manifest: dict[str, Any]
    rows: tuple[MetricRow, ...]
    summary_rows: tuple[dict[str, Any], ...]
    index_observations: tuple[IndexObservation, ...]
    assessments: tuple[HypothesisAssessment, ...]
    warnings: tuple[str, ...]


def analyze_run(run_directory: Path, *, write_artifacts: bool = True) -> AnalysisResult:
    metrics_path = run_directory / "metrics" / "results.csv"
    if not metrics_path.exists():
        raise RuntimeError(f"Metrics file not found: {metrics_path}")
    rows = tuple(_read_metric_rows(metrics_path))
    if not rows:
        raise RuntimeError(f"Metrics file is empty: {metrics_path}")
    observations_path = run_directory / "metrics" / "index_observations.csv"
    observations = tuple(
        _read_index_observations(observations_path)
        if observations_path.exists()
        else []
    )
    warnings: list[str] = []
    if not observations:
        warnings.append(
            "Indexgrößen und Erstellungszeiten wurden in diesem Run nicht erhoben."
        )
    manifest = read_json(run_directory / "manifest.json")
    result = AnalysisResult(
        manifest=manifest,
        rows=rows,
        summary_rows=tuple(build_summary_rows(list(rows))),
        index_observations=observations,
        assessments=tuple(
            assess_hypotheses(list(rows), list(observations), manifest)
        ),
        warnings=tuple(warnings),
    )
    if write_artifacts:
        write_analysis_artifacts(result, run_directory / "analysis")
    return result


def assess_hypotheses(
    rows: list[MetricRow],
    observations: list[IndexObservation],
    manifest: dict[str, Any] | None = None,
) -> list[HypothesisAssessment]:
    return [
        _assess_h1(rows),
        _assess_h2(rows),
        _assess_h3(rows, manifest or {}),
        _assess_h4(rows, observations),
    ]


def write_analysis_artifacts(
    result: AnalysisResult,
    analysis_directory: Path,
) -> dict[str, Path]:
    analysis_directory.mkdir(parents=True, exist_ok=True)
    json_path = analysis_directory / "hypothesis_assessment.json"
    csv_path = analysis_directory / "hypothesis_assessment.csv"
    payload = [asdict(item) for item in result.assessments]
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["hypothesis_id", "title", "status", "evidence"],
        )
        writer.writeheader()
        writer.writerows(payload)
    return {
        "hypothesis_assessment_json": json_path,
        "hypothesis_assessment_csv": csv_path,
    }


def _assess_h1(rows: list[MetricRow]) -> HypothesisAssessment:
    baseline = _group_by_scale(rows, "standard_category_filter", "baseline_none")
    indexed = _group_by_scale(rows, "standard_category_filter", "single_category")
    scales = sorted(set(baseline) & set(indexed))
    supported = bool(scales) and all(
        _all_ixscan(indexed[scale])
        and all(
            item.total_docs_examined <= 1.05 * max(item.n_returned, 1)
            for item in indexed[scale]
        )
        and max(item.total_docs_examined for item in indexed[scale])
        < min(item.total_docs_examined for item in baseline[scale])
        for scale in scales
    )
    return HypothesisAssessment(
        "H1",
        "Single-Field-Index reduziert den Suchaufwand",
        "unterstützt" if supported else "nicht unterstützt",
        _largest_scale_evidence(baseline, indexed, "Docs untersucht"),
    )


def _assess_h2(rows: list[MetricRow]) -> HypothesisAssessment:
    baseline = _group_by_scale(rows, "shop_filter_sort", "baseline_none")
    bad = _group_by_scale(rows, "shop_filter_sort", "compound_bad_sort_first")
    esr = _group_by_scale(rows, "shop_filter_sort", "compound_esr")
    scales = sorted(set(baseline) & set(bad) & set(esr))
    supported = bool(scales) and all(
        _all_ixscan(esr[scale])
        and not any(item.has_sort_stage for item in esr[scale])
        and max(item.total_docs_examined for item in esr[scale])
        < min(item.total_docs_examined for item in baseline[scale])
        and max(item.total_docs_examined for item in esr[scale])
        < min(item.total_docs_examined for item in bad[scale])
        and max(item.total_keys_examined for item in esr[scale])
        < min(item.total_keys_examined for item in bad[scale])
        for scale in scales
    )
    evidence = _largest_scale_evidence(bad, esr, "Keys untersucht")
    return HypothesisAssessment(
        "H2",
        "ESR-Reihenfolge verbessert den Compound-Zugriff",
        "unterstützt" if supported else "nicht unterstützt",
        evidence,
    )


def _assess_h3(
    rows: list[MetricRow],
    manifest: dict[str, Any],
) -> HypothesisAssessment:
    structural = True
    deltas: dict[str, float] = {}
    prevalence: dict[str, float] = {}
    for scenario in ("tag_search", "tag_search_selective"):
        baseline = _group_by_scale(rows, scenario, "baseline_none")
        indexed = _group_by_scale(rows, scenario, "multikey_tags")
        scales = sorted(set(baseline) & set(indexed))
        if not scales:
            structural = False
            continue
        structural = structural and all(
            _all_ixscan(indexed[scale])
            and max(item.total_docs_examined for item in indexed[scale])
            < min(item.total_docs_examined for item in baseline[scale])
            for scale in scales
        )
        largest = max(scales, key=lambda scale: indexed[scale][0].document_count)
        tag_name = "outdoor" if scenario == "tag_search" else "limited"
        seed_summary = manifest.get("seed_summaries", {}).get(largest, {})
        prevalence[scenario] = (
            int(seed_summary.get("tag_counts", {}).get(tag_name, 0))
            / max(int(seed_summary.get("document_count", 0)), 1)
            if seed_summary
            else _median(indexed[largest], "n_returned")
            / indexed[largest][0].document_count
        )
        deltas[scenario] = (
            _median(baseline[largest], "execution_time_ms")
            - _median(indexed[largest], "execution_time_ms")
        )
    temporal = (
        "tag_search" in deltas
        and "tag_search_selective" in deltas
        and deltas["tag_search_selective"] > deltas["tag_search"]
    )
    status = "unterstützt" if structural and temporal else (
        "gemischt" if structural else "nicht unterstützt"
    )
    evidence = (
        "Multikey strukturell wirksam; Prävalenz outdoor/limited "
        f"{prevalence.get('tag_search', 0):.1%}/"
        f"{prevalence.get('tag_search_selective', 0):.1%}; "
        "Laufzeitvorteil der selektiveren Variante "
        f"{'größer' if temporal else 'nicht größer oder nicht erhoben'}."
    )
    return HypothesisAssessment(
        "H3",
        "Multikey-Nutzen hängt von der Selektivität ab",
        status,
        evidence,
    )


def _assess_h4(
    rows: list[MetricRow],
    observations: list[IndexObservation],
) -> HypothesisAssessment:
    strategy_support: dict[str, bool] = {}
    for strategy in ("full_product_id", "partial_product_active"):
        grouped = _group_by_scale(rows, "active_product_lookup", strategy)
        if not grouped:
            strategy_support[strategy] = False
            continue
        strategy_support[strategy] = all(
            _all_ixscan(group)
            and all(
                item.total_docs_examined <= 1
                and item.total_keys_examined <= 1
                and item.n_returned == 1
                for item in group
            )
            for group in grouped.values()
        )
    partial_supported = strategy_support.get("partial_product_active", False)
    full_available = bool(
        _group_by_scale(rows, "active_product_lookup", "full_product_id")
    )
    query_supported = partial_supported and (
        not full_available or strategy_support.get("full_product_id", False)
    )
    full_size = _largest_index_size(observations, "full_product_id")
    partial_size = _largest_index_size(observations, "partial_product_active")
    sizes_available = full_size is not None and partial_size is not None
    smaller = sizes_available and partial_size < full_size
    status = (
        "unterstützt"
        if query_supported and full_available and smaller
        else "gemischt"
        if query_supported
        else "nicht unterstützt"
    )
    evidence = (
        f"Full Index: {_format_bytes(full_size)}, Partial Index: {_format_bytes(partial_size)}."
        if sizes_available
        else "Query-Zugriff bewertet; Indexgrößen wurden nicht erhoben."
    )
    return HypothesisAssessment(
        "H4",
        "Partial Index bleibt präzise und ist kleiner",
        status,
        evidence,
    )


def _group_by_scale(
    rows: list[MetricRow],
    scenario: str,
    strategy: str,
) -> dict[str, list[MetricRow]]:
    grouped: dict[str, list[MetricRow]] = {}
    for row in rows:
        if row.scenario == scenario and row.strategy == strategy:
            grouped.setdefault(row.scale_name, []).append(row)
    return grouped


def _all_ixscan(rows: list[MetricRow]) -> bool:
    return bool(rows) and all("IXSCAN" in row.winning_stage_summary for row in rows)


def _median(rows: list[MetricRow], attribute: str) -> float:
    return float(median(getattr(item, attribute) for item in rows))


def _largest_scale_evidence(
    first: dict[str, list[MetricRow]],
    second: dict[str, list[MetricRow]],
    label: str,
) -> str:
    scales = set(first) & set(second)
    if not scales:
        return "Vergleichsdaten nicht vollständig erhoben."
    largest = max(scales, key=lambda scale: first[scale][0].document_count)
    return (
        f"{label} bei {first[largest][0].document_count:,} Dokumenten: "
        f"{_median(first[largest], 'total_docs_examined' if 'Docs' in label else 'total_keys_examined'):,.0f} "
        f"vs. {_median(second[largest], 'total_docs_examined' if 'Docs' in label else 'total_keys_examined'):,.0f}."
    )


def _largest_index_size(
    observations: list[IndexObservation],
    strategy: str,
) -> int | None:
    matches = [item for item in observations if item.strategy == strategy]
    if not matches:
        return None
    largest_count = max(item.document_count for item in matches)
    sizes = [item.size_bytes for item in matches if item.document_count == largest_count]
    return int(median(sizes)) if sizes else None


def _format_bytes(value: int | None) -> str:
    if value is None:
        return "nicht erhoben"
    return f"{value / 1024:.1f} KiB"


def _read_metric_rows(path: Path) -> list[MetricRow]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return [
            MetricRow(
                run_id=row["run_id"],
                profile=row["profile"],
                scale_name=row["scale_name"],
                document_count=int(row["document_count"]),
                scenario=row["scenario"],
                strategy=row["strategy"],
                repetition=int(row["repetition"]),
                random_seed=int(row["random_seed"]),
                execution_time_ms=float(row["execution_time_ms"]),
                total_docs_examined=int(row["total_docs_examined"]),
                total_keys_examined=int(row["total_keys_examined"]),
                n_returned=int(row["n_returned"]),
                has_sort_stage=row["has_sort_stage"].lower() == "true",
                winning_stage_summary=row["winning_stage_summary"],
                index_name_used=row["index_name_used"] or None,
                raw_explain_path=row["raw_explain_path"] or None,
                created_at=row["created_at"],
            )
            for row in csv.DictReader(handle)
        ]


def _read_index_observations(path: Path) -> list[IndexObservation]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        observations: list[IndexObservation] = []
        for row in csv.DictReader(handle):
            keys = json.loads(row["keys"])
            partial = (
                json.loads(row["partial_filter_expression"])
                if row["partial_filter_expression"]
                else None
            )
            observations.append(
                IndexObservation(
                    run_id=row["run_id"],
                    profile=row["profile"],
                    scale_name=row["scale_name"],
                    document_count=int(row["document_count"]),
                    scenario=row["scenario"],
                    strategy=row["strategy"],
                    index_name=row["index_name"],
                    keys=tuple((str(key), int(value)) for key, value in keys.items()),
                    partial_filter_expression=partial,
                    build_time_ms=float(row["build_time_ms"]),
                    size_bytes=int(row["size_bytes"]),
                )
            )
        return observations
