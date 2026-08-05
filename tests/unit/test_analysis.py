from mongodb_indexing_lab.benchmark.analysis import assess_index_sets
from mongodb_indexing_lab.benchmark.metrics import IndexObservation, MetricRow, WriteMetricRow


def _read(scenario: str, strategy: str, time_ms: float, docs: int) -> MetricRow:
    return MetricRow(
        "demo", "full", "medium", 100_000, scenario, strategy, 1, 42,
        time_ms, docs, docs, 24, False, "FETCH > IXSCAN", "idx", None, "now"
    )


def _write(strategy: str, operation: str, time_ms: float) -> WriteMetricRow:
    return WriteMetricRow(
        "demo", "full", "medium", 100_000, strategy, operation, 1, 100,
        time_ms, 100, "now"
    )


def test_assessment_reports_scenario_storage_and_write_leaders_without_overall_score() -> None:
    rows = [
        _read("q1_narrow", "B", 10, 100_000),
        _read("q1_narrow", "L", 2, 24),
        _read("q1_narrow", "W1", 3, 24),
        _read("q1_narrow", "W2", 4, 24),
    ]
    observations = [
        IndexObservation("demo", "full", "medium", 100_000, "q1_narrow", name,
                         "uq_product_id", (("productId", 1),), None, 1, 10,
                         True, total)
        for name, total in (("B", 100), ("L", 400), ("W1", 300), ("W2", 200))
    ]
    writes = [
        _write(strategy, operation, time)
        for operation in ("w1_insert", "w2a_stock_update", "w2b_price_update")
        for strategy, time in (("B", 1), ("L", 4), ("W1", 3), ("W2", 2))
    ]

    assessments = assess_index_sets(rows, observations, writes)
    by_id = {item.comparison_id: item for item in assessments}

    assert "L" in by_id["READ-q1_narrow"].evidence
    assert "B" in by_id["STORAGE"].evidence
    assert "B" in by_id["WRITE-w1_insert"].evidence
    assert "DOMINANCE" in by_id
    assert "RECOMMEND-READ" in by_id
    assert "RECOMMEND-RESOURCE" in by_id
    assert all("Gesamtscore" not in item.evidence for item in assessments)
