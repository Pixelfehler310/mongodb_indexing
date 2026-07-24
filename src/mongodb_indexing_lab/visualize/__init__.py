from pathlib import Path

from mongodb_indexing_lab.benchmark.analysis import analyze_run
from mongodb_indexing_lab.benchmark.artifacts import resolve_run_directory
from mongodb_indexing_lab.visualize.charts import generate_charts
from mongodb_indexing_lab.visualize.dashboard import generate_dashboard
from mongodb_indexing_lab.visualize.summary import generate_summary


def generate_visual_report(run_directory):
    run_directory = Path(run_directory)
    analysis = analyze_run(run_directory, write_artifacts=True)
    chart_paths = generate_charts(run_directory, analysis)
    dashboard_path = generate_dashboard(run_directory, chart_paths, analysis)
    summary_path = generate_summary(run_directory, chart_paths, analysis)
    result = dict(chart_paths)
    result["dashboard_html"] = dashboard_path
    result["summary_markdown"] = summary_path
    result["hypothesis_assessment_json"] = (
        run_directory / "analysis" / "hypothesis_assessment.json"
    )
    result["hypothesis_assessment_csv"] = (
        run_directory / "analysis" / "hypothesis_assessment.csv"
    )
    return result


__all__ = ["generate_visual_report", "resolve_run_directory"]
