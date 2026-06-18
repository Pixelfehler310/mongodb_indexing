from __future__ import annotations

from html import escape
import importlib
from pathlib import Path

from mongodb_indexing_lab.benchmark.artifacts import read_json


def generate_dashboard(run_directory: Path, chart_paths: dict[str, Path]) -> Path:
    manifest = read_json(run_directory / "manifest.json")
    summary_csv = run_directory / "metrics" / "summary_by_scenario.csv"
    table_html = ""
    if summary_csv.exists() and summary_csv.read_text(encoding="utf-8").strip():
        pandas = _require_pandas()
        summary_frame = pandas.read_csv(summary_csv)
        table_html = summary_frame.to_html(index=False, classes="summary-table")

    chart_sections = "\n".join(
        f"<section><h2>{escape(name.replace('_', ' ').title())}</h2>"
        f"<img src=\"../charts/{path.name}\" alt=\"{escape(name)}\" /></section>"
        for name, path in chart_paths.items()
    )

    html = f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <title>MongoDB Indexing Benchmark Dashboard</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #1a1a1a; }}
    .meta {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
    .card {{ border: 1px solid #d8d8d8; border-radius: 8px; padding: 1rem; background: #fafafa; }}
    img {{ max-width: 100%; border: 1px solid #d8d8d8; border-radius: 6px; }}
    .summary-table {{ border-collapse: collapse; width: 100%; margin-top: 1rem; }}
    .summary-table th, .summary-table td {{ border: 1px solid #d8d8d8; padding: 0.5rem; text-align: left; }}
  </style>
</head>
<body>
  <h1>Benchmark Dashboard: {escape(str(manifest.get('run_id', 'unknown')))}</h1>
  <div class=\"meta\">
    <div class=\"card\"><strong>Profile</strong><br />{escape(str(manifest.get('profile')))}</div>
    <div class=\"card\"><strong>MongoDB</strong><br />{escape(str(manifest.get('mongo_version')))}</div>
    <div class=\"card\"><strong>Seed</strong><br />{escape(str(manifest.get('config', {}).get('random_seed')))}</div>
    <div class=\"card\"><strong>Started</strong><br />{escape(str(manifest.get('started_at')))}</div>
  </div>
  {chart_sections}
  <section>
    <h2>Median Metrics by Scenario</h2>
    {table_html}
  </section>
</body>
</html>
"""
    output_path = run_directory / "report" / "dashboard.html"
    output_path.write_text(html, encoding="utf-8")
    return output_path


def _require_pandas():
  try:
    pandas = importlib.import_module("pandas")
  except ImportError as exc:  # pragma: no cover - depends on environment
    raise RuntimeError(
      "pandas is required to generate the HTML dashboard. Install pip install -e .[visual] "
      "or pip install -e .[all]."
    ) from exc
  return pandas
