from mongodb_indexing_lab.benchmark.artifacts import resolve_run_directory
from mongodb_indexing_lab.visualize.charts import generate_charts
from mongodb_indexing_lab.visualize.dashboard import generate_dashboard
from mongodb_indexing_lab.visualize.summary import generate_summary


def generate_visual_report(run_directory):
    chart_paths = generate_charts(run_directory)
    dashboard_path = generate_dashboard(run_directory, chart_paths)
    summary_path = generate_summary(run_directory, chart_paths)
    result = dict(chart_paths)
    result["dashboard_html"] = dashboard_path
    result["summary_markdown"] = summary_path
    return result


__all__ = ["generate_visual_report", "resolve_run_directory"]
