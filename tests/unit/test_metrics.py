from pathlib import Path

from mongodb_indexing_lab.benchmark.metrics import MetricRow, build_summary_rows, write_metric_artifacts


def test_results_csv_roundtrip(tmp_path: Path) -> None:
    row = MetricRow(
        run_id="demo",
        profile="smoke",
        scale_name="tiny",
        document_count=1000,
        scenario="standard_category_filter",
        strategy="baseline_none",
        repetition=1,
        random_seed=42,
        execution_time_ms=12.5,
        total_docs_examined=1000,
        total_keys_examined=0,
        n_returned=180,
        has_sort_stage=False,
        winning_stage_summary="COLLSCAN",
        index_name_used=None,
        raw_explain_path="raw/1.json",
        created_at="2026-06-17T15:30:00+00:00",
    )

    paths = write_metric_artifacts([row], tmp_path)

    assert paths["results_csv"].exists()
    assert paths["results_json"].exists()
    assert paths["summary_csv"].exists()
    assert "standard_category_filter" in paths["results_csv"].read_text(encoding="utf-8")


def test_median_and_aggregate_summaries_are_computed() -> None:
    rows = [
        MetricRow("demo", "smoke", "tiny", 1000, "tag_search", "baseline_none", 1, 42, 10.0, 1000, 0, 200, False, "COLLSCAN", None, None, "x"),
        MetricRow("demo", "smoke", "tiny", 1000, "tag_search", "baseline_none", 2, 42, 12.0, 1000, 0, 200, False, "COLLSCAN", None, None, "x"),
    ]

    summary = build_summary_rows(rows)

    assert summary[0]["median_execution_time_ms"] == 11.0
    assert summary[0]["docs_examined_per_returned"] == 5.0
