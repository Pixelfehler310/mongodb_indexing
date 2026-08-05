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
    WriteMetricRow,
    build_summary_rows,
    build_write_summary_rows,
)


@dataclass(frozen=True, slots=True)
class ComparisonAssessment:
    comparison_id: str
    title: str
    status: str
    evidence: str


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    manifest: dict[str, Any]
    rows: tuple[MetricRow, ...]
    summary_rows: tuple[dict[str, Any], ...]
    index_observations: tuple[IndexObservation, ...]
    write_rows: tuple[WriteMetricRow, ...]
    write_summary_rows: tuple[dict[str, Any], ...]
    assessments: tuple[ComparisonAssessment, ...]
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
        _read_index_observations(observations_path) if observations_path.exists() else []
    )
    writes_path = run_directory / "metrics" / "write_results.csv"
    write_rows = tuple(_read_write_rows(writes_path) if writes_path.exists() else [])
    warnings: list[str] = []
    if not observations:
        warnings.append("Indexspeicher und Erstellungszeiten wurden nicht erhoben.")
    if not write_rows:
        warnings.append("Write-Batches wurden nicht erhoben.")
    manifest = read_json(run_directory / "manifest.json")
    result = AnalysisResult(
        manifest=manifest,
        rows=rows,
        summary_rows=tuple(build_summary_rows(list(rows))),
        index_observations=observations,
        write_rows=write_rows,
        write_summary_rows=tuple(build_write_summary_rows(list(write_rows))),
        assessments=tuple(assess_index_sets(list(rows), list(observations), list(write_rows))),
        warnings=tuple(warnings),
    )
    if write_artifacts:
        write_analysis_artifacts(result, run_directory / "analysis")
    return result


def assess_index_sets(
    rows: list[MetricRow],
    observations: list[IndexObservation],
    write_rows: list[WriteMetricRow],
) -> list[ComparisonAssessment]:
    assessments: list[ComparisonAssessment] = []
    dimensions: dict[str, dict[str, float]] = {}
    read_leaders: dict[str, str] = {}
    scenarios = sorted({row.scenario for row in rows})
    for scenario in scenarios:
        scenario_rows = [row for row in rows if row.scenario == scenario]
        largest_count = max(row.document_count for row in scenario_rows)
        largest = [row for row in scenario_rows if row.document_count == largest_count]
        strategies = sorted({row.strategy for row in largest})
        latency = {
            strategy: float(
                median(row.execution_time_ms for row in largest if row.strategy == strategy)
            )
            for strategy in strategies
        }
        docs = {
            strategy: float(
                median(row.total_docs_examined for row in largest if row.strategy == strategy)
            )
            for strategy in strategies
        }
        keys = {
            strategy: float(
                median(row.total_keys_examined for row in largest if row.strategy == strategy)
            )
            for strategy in strategies
        }
        fastest = min(latency, key=latency.get)
        least_docs = min(docs, key=docs.get)
        dimensions[f"read:{scenario}"] = latency
        dimensions[f"scan_work:{scenario}"] = {
            strategy: docs[strategy] + keys[strategy] for strategy in strategies
        }
        read_leaders[scenario] = fastest
        assessments.append(
            ComparisonAssessment(
                comparison_id=f"READ-{scenario}",
                title=f"Szenariolokaler Lesevergleich: {scenario}",
                status="szenariolokal",
                evidence=(
                    f"Bei {largest_count:,} Dokumenten: niedrigste Medianlatenz {fastest} "
                    f"({latency[fastest]:.3f} ms); geringster Dokumentaufwand {least_docs} "
                    f"({docs[least_docs]:,.0f} untersucht)."
                ),
            )
        )

    storage = _set_storage_at_largest_scale(observations)
    if storage:
        smallest = min(storage, key=storage.get)
        dimensions["storage"] = {name: float(value) for name, value in storage.items()}
        assessments.append(
            ComparisonAssessment(
                comparison_id="STORAGE",
                title="Speichervergleich vollständiger Indexsets",
                status="ressourcenlokal",
                evidence=(
                    f"Kleinster gemessener Gesamtindexspeicher: {smallest} "
                    f"mit {storage[smallest] / 1024:.1f} KiB."
                ),
            )
        )

    write_leaders: dict[str, str] = {}
    for operation in sorted({row.operation for row in write_rows}):
        operation_rows = [row for row in write_rows if row.operation == operation]
        largest_count = max(row.document_count for row in operation_rows)
        largest = [row for row in operation_rows if row.document_count == largest_count]
        medians = {
            strategy: float(
                median(
                    row.execution_time_ms
                    for row in largest
                    if row.strategy == strategy
                )
            )
            for strategy in sorted({row.strategy for row in largest})
        }
        fastest = min(medians, key=medians.get)
        dimensions[f"write:{operation}"] = medians
        write_leaders[operation] = fastest
        assessments.append(
            ComparisonAssessment(
                comparison_id=f"WRITE-{operation}",
                title=f"Write-Vergleich: {operation}",
                status="ressourcenlokal",
                evidence=(
                    f"Bei {largest_count:,} Dokumenten: niedrigste Medianlatenz {fastest} "
                    f"({medians[fastest]:.3f} ms)."
                ),
            )
        )
    dominance = _dominance_pairs(dimensions)
    assessments.append(
        ComparisonAssessment(
            comparison_id="DOMINANCE",
            title="Pareto-Dominanz über die getrennten Messdimensionen",
            status="mehrdimensional",
            evidence=(
                "; ".join(f"{left} dominiert {right}" for left, right in dominance)
                if dominance
                else "Kein Set ist in allen erhobenen Dimensionen ohne Nachteil und mindestens einmal strikt besser."
            ),
        )
    )
    if read_leaders:
        assessments.append(
            ComparisonAssessment(
                comparison_id="RECOMMEND-READ",
                title="Bedingte Empfehlung bei Lesepriorität",
                status="prioritätsgebunden",
                evidence="; ".join(
                    f"{scenario}: {strategy}"
                    for scenario, strategy in sorted(read_leaders.items())
                ),
            )
        )
    if storage or write_leaders:
        resource_parts = []
        if storage:
            resource_parts.append(f"Speicher: {min(storage, key=storage.get)}")
        resource_parts.extend(
            f"{operation}: {strategy}"
            for operation, strategy in sorted(write_leaders.items())
        )
        assessments.append(
            ComparisonAssessment(
                comparison_id="RECOMMEND-RESOURCE",
                title="Bedingte Empfehlung bei Ressourcen- oder Write-Priorität",
                status="prioritätsgebunden",
                evidence="; ".join(resource_parts),
            )
        )
    return assessments


def _dominance_pairs(
    dimensions: dict[str, dict[str, float]],
) -> list[tuple[str, str]]:
    if not dimensions:
        return []
    strategies = set.intersection(*(set(values) for values in dimensions.values()))
    pairs: list[tuple[str, str]] = []
    for left in sorted(strategies):
        for right in sorted(strategies):
            if left == right:
                continue
            comparisons = [values[left] <= values[right] for values in dimensions.values()]
            strict = [values[left] < values[right] for values in dimensions.values()]
            if all(comparisons) and any(strict):
                pairs.append((left, right))
    return pairs


def write_analysis_artifacts(
    result: AnalysisResult, analysis_directory: Path
) -> dict[str, Path]:
    analysis_directory.mkdir(parents=True, exist_ok=True)
    json_path = analysis_directory / "comparison_assessment.json"
    csv_path = analysis_directory / "comparison_assessment.csv"
    payload = [asdict(item) for item in result.assessments]
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["comparison_id", "title", "status", "evidence"]
        )
        writer.writeheader()
        writer.writerows(payload)
    return {"comparison_assessment_json": json_path, "comparison_assessment_csv": csv_path}


def _set_storage_at_largest_scale(
    observations: list[IndexObservation],
) -> dict[str, int]:
    usable = [item for item in observations if item.set_total_size_bytes > 0]
    if not usable:
        return {}
    largest_count = max(item.document_count for item in usable)
    return {
        strategy: int(
            median(
                item.set_total_size_bytes
                for item in usable
                if item.document_count == largest_count and item.strategy == strategy
            )
        )
        for strategy in sorted(
            {
                item.strategy
                for item in usable
                if item.document_count == largest_count
            }
        )
    }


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
                    unique=row.get("unique", "false").lower() == "true",
                    set_total_size_bytes=int(row.get("set_total_size_bytes") or 0),
                )
            )
        return observations


def _read_write_rows(path: Path) -> list[WriteMetricRow]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return [
            WriteMetricRow(
                run_id=row["run_id"],
                profile=row["profile"],
                scale_name=row["scale_name"],
                document_count=int(row["document_count"]),
                strategy=row["strategy"],
                operation=row["operation"],
                repetition=int(row["repetition"]),
                batch_size=int(row["batch_size"]),
                execution_time_ms=float(row["execution_time_ms"]),
                affected_count=int(row["affected_count"]),
                created_at=row["created_at"],
            )
            for row in csv.DictReader(handle)
        ]
