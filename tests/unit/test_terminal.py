from pathlib import Path

from rich.console import Console

from mongodb_indexing_lab.benchmark.metrics import MetricRow
from mongodb_indexing_lab.terminal import RichBenchmarkReporter


def test_rich_reporter_prints_scenario_summary_tables(tmp_path: Path) -> None:
    console = Console(record=True, width=140)
    reporter = RichBenchmarkReporter(console)
    reporter.measurement_complete(
        MetricRow(
            run_id="demo",
            profile="smoke",
            scale_name="tiny",
            document_count=1000,
            scenario="standard_category_filter",
            strategy="baseline_none",
            repetition=1,
            random_seed=42,
            execution_time_ms=10.0,
            total_docs_examined=1000,
            total_keys_examined=0,
            n_returned=181,
            has_sort_stage=False,
            winning_stage_summary="COLLSCAN",
            index_name_used=None,
            raw_explain_path=None,
            created_at="2026-06-18T00:00:00+00:00",
        )
    )

    reporter.finish(run_directory=tmp_path, row_count=1, warnings=[])

    output = console.export_text()
    assert "Scenario Summaries" in output
    assert "Scenario: standard_category_filter" in output
    assert "baseline_none" in output