from pathlib import Path

from mongodb_indexing_lab.benchmark.metrics import (
    IndexObservation,
    MetricRow,
    WriteMetricRow,
    build_summary_rows,
    write_index_observation_artifacts,
    write_metric_artifacts,
    write_write_metric_artifacts,
)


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
    assert summary[0]["q1_execution_time_ms"] == 10.5
    assert summary[0]["q3_execution_time_ms"] == 11.5
    assert summary[0]["iqr_execution_time_ms"] == 1.0
    assert summary[0]["result_hit_rate"] == 0.2
    assert summary[0]["baseline_execution_time_delta_ms"] == 0.0
    assert summary[0]["baseline_docs_examined_delta"] == 0


def test_index_observations_are_written_as_csv_and_json(tmp_path: Path) -> None:
    observation = IndexObservation(
        run_id="demo",
        profile="smoke",
        scale_name="tiny",
        document_count=1_000,
        scenario="active_product_lookup",
        strategy="full_product_id",
        index_name="idx_product_id_full",
        keys=(("productId", 1),),
        partial_filter_expression=None,
        build_time_ms=2.5,
        size_bytes=8_192,
    )

    paths = write_index_observation_artifacts([observation], tmp_path)

    assert paths["index_observations_csv"].exists()
    assert paths["index_observations_json"].exists()
    assert "idx_product_id_full" in paths["index_observations_csv"].read_text(
        encoding="utf-8"
    )


def test_write_metrics_include_median_and_iqr_artifacts(tmp_path: Path) -> None:
    rows = [
        WriteMetricRow("demo", "full", "tiny", 1000, "B", "w1_insert", 1, 100, 8.0, 100, "x"),
        WriteMetricRow("demo", "full", "tiny", 1000, "B", "w1_insert", 2, 100, 12.0, 100, "x"),
    ]

    paths = write_write_metric_artifacts(rows, tmp_path)

    assert paths["write_results_csv"].exists()
    summary = paths["write_summary_csv"].read_text(encoding="utf-8")
    assert "10.0" in summary
    assert "2.0" in summary
