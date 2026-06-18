from __future__ import annotations

import importlib
from pathlib import Path

from mongodb_indexing_lab.benchmark.artifacts import read_json


def generate_summary(run_directory: Path, chart_paths: dict[str, Path]) -> Path:
    manifest = read_json(run_directory / "manifest.json")
    summary_csv = run_directory / "metrics" / "summary_by_scenario.csv"
    observations = _build_observations(summary_csv)
    chart_lines = "\n".join(f"- charts/{path.name}" for path in chart_paths.values())
    content = f"""# Benchmark Summary: {manifest.get('run_id')}

## Run Configuration

- Profile: {manifest.get('profile')}
- MongoDB version: {manifest.get('mongo_version')}
- Random seed: {manifest.get('config', {}).get('random_seed')}
- Scales: {', '.join(manifest.get('scales', {}).keys())}
- Warmups: {manifest.get('warmups')}
- Repetitions: {manifest.get('repetitions')}

## Key Observations

{observations}

## Generated Charts

{chart_lines}

## Notes for Seminar Write-Up

- Methodology notes: interpret execution time together with docs examined and keys examined.
- Anomalies: inspect raw explain JSON for unexpected plan changes or sort-stage behavior.
- Interpretation cautions: timing variance is expected; use medians and structural planner signals as primary evidence.
"""
    output_path = run_directory / "report" / "summary.md"
    output_path.write_text(content, encoding="utf-8")
    return output_path


def _build_observations(summary_csv: Path) -> str:
    if not summary_csv.exists() or not summary_csv.read_text(encoding="utf-8").strip():
        return "- No summary metrics available yet."
    pandas = _require_pandas()
    summary_frame = pandas.read_csv(summary_csv)
    lines: list[str] = []
    for scenario_name in summary_frame["scenario"].drop_duplicates():
        scenario_rows = summary_frame[summary_frame["scenario"] == scenario_name]
        best_row = scenario_rows.sort_values(
            ["median_total_docs_examined", "median_execution_time_ms"],
            ascending=[True, True],
        ).iloc[0]
        lines.append(
            "- "
            f"{scenario_name}: best observed strategy was {best_row['strategy']} with median "
            f"execution time {best_row['median_execution_time_ms']} ms and median "
            f"docs examined {best_row['median_total_docs_examined']}."
        )
    return "\n".join(lines)


def _require_pandas():
    try:
        pandas = importlib.import_module("pandas")
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "pandas is required to generate the markdown summary. Install pip install -e .[visual] "
            "or pip install -e .[all]."
        ) from exc
    return pandas