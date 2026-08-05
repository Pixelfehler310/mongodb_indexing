from __future__ import annotations

from dataclasses import asdict, dataclass, fields
import csv
import json
from pathlib import Path
from statistics import median, quantiles
from typing import Any


@dataclass(frozen=True, slots=True)
class MetricRow:
    run_id: str
    profile: str
    scale_name: str
    document_count: int
    scenario: str
    strategy: str
    repetition: int
    random_seed: int
    execution_time_ms: float
    total_docs_examined: int
    total_keys_examined: int
    n_returned: int
    has_sort_stage: bool
    winning_stage_summary: str
    index_name_used: str | None
    raw_explain_path: str | None
    created_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class IndexObservation:
    run_id: str
    profile: str
    scale_name: str
    document_count: int
    scenario: str
    strategy: str
    index_name: str
    keys: tuple[tuple[str, int], ...]
    partial_filter_expression: dict[str, Any] | None
    build_time_ms: float
    size_bytes: int
    unique: bool = False
    set_total_size_bytes: int = 0

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["keys"] = json.dumps(dict(self.keys), separators=(",", ":"))
        payload["partial_filter_expression"] = (
            json.dumps(self.partial_filter_expression, separators=(",", ":"))
            if self.partial_filter_expression is not None
            else ""
        )
        return payload


@dataclass(frozen=True, slots=True)
class WriteMetricRow:
    run_id: str
    profile: str
    scale_name: str
    document_count: int
    strategy: str
    operation: str
    repetition: int
    batch_size: int
    execution_time_ms: float
    affected_count: int
    created_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def write_metric_artifacts(rows: list[MetricRow], metrics_directory: Path) -> dict[str, Path]:
    metrics_directory.mkdir(parents=True, exist_ok=True)
    results_csv_path = metrics_directory / "results.csv"
    results_json_path = metrics_directory / "results.json"
    summary_csv_path = metrics_directory / "summary_by_scenario.csv"

    field_names = [item.name for item in fields(MetricRow)]
    with results_csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=field_names)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.to_dict())

    with results_json_path.open("w", encoding="utf-8") as handle:
        json.dump([row.to_dict() for row in rows], handle, indent=2)

    summary_rows = build_summary_rows(rows)
    if summary_rows:
        with summary_csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(summary_rows[0].keys()))
            writer.writeheader()
            writer.writerows(summary_rows)
    else:
        summary_csv_path.write_text("", encoding="utf-8")

    return {
        "results_csv": results_csv_path,
        "results_json": results_json_path,
        "summary_csv": summary_csv_path,
    }


def write_index_observation_artifacts(
    observations: list[IndexObservation],
    metrics_directory: Path,
) -> dict[str, Path]:
    metrics_directory.mkdir(parents=True, exist_ok=True)
    csv_path = metrics_directory / "index_observations.csv"
    json_path = metrics_directory / "index_observations.json"
    field_names = [item.name for item in fields(IndexObservation)]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=field_names)
        writer.writeheader()
        for observation in observations:
            writer.writerow(observation.to_dict())
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump([observation.to_dict() for observation in observations], handle, indent=2)
    return {
        "index_observations_csv": csv_path,
        "index_observations_json": json_path,
    }


def write_write_metric_artifacts(
    rows: list[WriteMetricRow], metrics_directory: Path
) -> dict[str, Path]:
    metrics_directory.mkdir(parents=True, exist_ok=True)
    csv_path = metrics_directory / "write_results.csv"
    json_path = metrics_directory / "write_results.json"
    summary_path = metrics_directory / "write_summary.csv"
    field_names = [item.name for item in fields(WriteMetricRow)]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=field_names)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.to_dict())
    json_path.write_text(
        json.dumps([row.to_dict() for row in rows], indent=2), encoding="utf-8"
    )
    summaries = build_write_summary_rows(rows)
    if summaries:
        with summary_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(summaries[0]))
            writer.writeheader()
            writer.writerows(summaries)
    else:
        summary_path.write_text("", encoding="utf-8")
    return {
        "write_results_csv": csv_path,
        "write_results_json": json_path,
        "write_summary_csv": summary_path,
    }


def build_write_summary_rows(rows: list[WriteMetricRow]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, int, str, str, int], list[WriteMetricRow]] = {}
    for row in rows:
        key = (
            row.scale_name,
            row.document_count,
            row.strategy,
            row.operation,
            row.batch_size,
        )
        grouped.setdefault(key, []).append(row)
    summaries: list[dict[str, Any]] = []
    for key in sorted(grouped):
        scale_name, document_count, strategy, operation, batch_size = key
        times = sorted(item.execution_time_ms for item in grouped[key])
        if len(times) == 1:
            q1 = q3 = times[0]
        else:
            q1, _, q3 = quantiles(times, n=4, method="inclusive")
        summaries.append(
            {
                "scale_name": scale_name,
                "document_count": document_count,
                "strategy": strategy,
                "operation": operation,
                "batch_size": batch_size,
                "median_execution_time_ms": round(median(times), 3),
                "q1_execution_time_ms": round(q1, 3),
                "q3_execution_time_ms": round(q3, 3),
                "iqr_execution_time_ms": round(q3 - q1, 3),
                "median_affected_count": int(
                    median(item.affected_count for item in grouped[key])
                ),
            }
        )
    return summaries


def build_summary_rows(rows: list[MetricRow]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, int, str, str], list[MetricRow]] = {}
    for row in rows:
        key = (row.scale_name, row.document_count, row.scenario, row.strategy)
        grouped.setdefault(key, []).append(row)

    summaries: list[dict[str, Any]] = []
    for key in sorted(grouped):
        scale_name, document_count, scenario, strategy = key
        group_rows = grouped[key]
        median_time = median(item.execution_time_ms for item in group_rows)
        execution_times = sorted(item.execution_time_ms for item in group_rows)
        if len(execution_times) == 1:
            q1_time = q3_time = execution_times[0]
        else:
            q1_time, _, q3_time = quantiles(
                execution_times,
                n=4,
                method="inclusive",
            )
        min_time = min(item.execution_time_ms for item in group_rows)
        max_time = max(item.execution_time_ms for item in group_rows)
        median_docs = median(item.total_docs_examined for item in group_rows)
        median_keys = median(item.total_keys_examined for item in group_rows)
        median_returned = median(item.n_returned for item in group_rows)
        sort_stage_rate = sum(1 for item in group_rows if item.has_sort_stage) / len(group_rows)
        docs_examined_per_returned = median_docs / max(median_returned, 1)
        summaries.append(
            {
                "scale_name": scale_name,
                "document_count": document_count,
                "scenario": scenario,
                "strategy": strategy,
                "median_execution_time_ms": round(median_time, 3),
                "min_execution_time_ms": round(min_time, 3),
                "max_execution_time_ms": round(max_time, 3),
                "q1_execution_time_ms": round(q1_time, 3),
                "q3_execution_time_ms": round(q3_time, 3),
                "iqr_execution_time_ms": round(q3_time - q1_time, 3),
                "median_total_docs_examined": int(median_docs),
                "median_total_keys_examined": int(median_keys),
                "median_n_returned": int(median_returned),
                "docs_examined_per_returned": round(docs_examined_per_returned, 3),
                "result_hit_rate": round(
                    median_returned / max(document_count, 1),
                    6,
                ),
                "sort_stage_rate": round(sort_stage_rate, 3),
            }
        )
    baselines = {
        (row["scale_name"], row["document_count"], row["scenario"]): row
        for row in summaries
        if row["strategy"] in {"B", "baseline_none"}
    }
    for row in summaries:
        baseline = baselines.get(
            (row["scale_name"], row["document_count"], row["scenario"])
        )
        row["baseline_execution_time_delta_ms"] = (
            round(
                row["median_execution_time_ms"]
                - baseline["median_execution_time_ms"],
                3,
            )
            if baseline
            else None
        )
        row["baseline_docs_examined_delta"] = (
            row["median_total_docs_examined"]
            - baseline["median_total_docs_examined"]
            if baseline
            else None
        )
        row["baseline_keys_examined_delta"] = (
            row["median_total_keys_examined"]
            - baseline["median_total_keys_examined"]
            if baseline
            else None
        )
    return summaries
