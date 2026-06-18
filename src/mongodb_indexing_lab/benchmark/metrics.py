from __future__ import annotations

from dataclasses import asdict, dataclass, fields
import csv
import json
from pathlib import Path
from statistics import median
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
                "median_total_docs_examined": int(median_docs),
                "median_total_keys_examined": int(median_keys),
                "median_n_returned": int(median_returned),
                "docs_examined_per_returned": round(docs_examined_per_returned, 3),
                "sort_stage_rate": round(sort_stage_rate, 3),
            }
        )
    return summaries
