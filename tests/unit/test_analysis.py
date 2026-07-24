from mongodb_indexing_lab.benchmark.analysis import assess_hypotheses
from mongodb_indexing_lab.benchmark.metrics import IndexObservation, MetricRow


def _row(
    scenario: str,
    strategy: str,
    *,
    docs: int,
    keys: int,
    returned: int,
    time_ms: float,
    stage: str,
    index_name: str | None = None,
    sort: bool = False,
) -> MetricRow:
    return MetricRow(
        "demo",
        "seminar",
        "large",
        500_000,
        scenario,
        strategy,
        1,
        42,
        time_ms,
        docs,
        keys,
        returned,
        sort,
        stage,
        index_name,
        None,
        "now",
    )


def test_hypotheses_are_assessed_from_structural_and_index_evidence() -> None:
    rows = [
        _row("standard_category_filter", "baseline_none", docs=500_000, keys=0, returned=90_000, time_ms=110, stage="COLLSCAN"),
        _row("standard_category_filter", "single_category", docs=90_000, keys=90_000, returned=90_000, time_ms=60, stage="FETCH > IXSCAN", index_name="idx_category"),
        _row("shop_filter_sort", "baseline_none", docs=500_000, keys=0, returned=70_000, time_ms=180, stage="SORT > COLLSCAN", sort=True),
        _row("shop_filter_sort", "compound_bad_sort_first", docs=500_000, keys=500_000, returned=70_000, time_ms=700, stage="FETCH > IXSCAN", index_name="idx_bad"),
        _row("shop_filter_sort", "compound_esr", docs=70_000, keys=70_000, returned=70_000, time_ms=90, stage="FETCH > IXSCAN", index_name="idx_esr"),
        _row("tag_search", "baseline_none", docs=500_000, keys=0, returned=270_000, time_ms=140, stage="COLLSCAN"),
        _row("tag_search", "multikey_tags", docs=270_000, keys=270_000, returned=270_000, time_ms=200, stage="FETCH > IXSCAN", index_name="idx_tags"),
        _row("tag_search_selective", "baseline_none", docs=500_000, keys=0, returned=100_000, time_ms=140, stage="COLLSCAN"),
        _row("tag_search_selective", "multikey_tags", docs=100_000, keys=100_000, returned=100_000, time_ms=70, stage="FETCH > IXSCAN", index_name="idx_tags"),
        _row("active_product_lookup", "baseline_none", docs=500_000, keys=0, returned=1, time_ms=140, stage="COLLSCAN"),
        _row("active_product_lookup", "full_product_id", docs=1, keys=1, returned=1, time_ms=0, stage="FETCH > IXSCAN", index_name="idx_full"),
        _row("active_product_lookup", "partial_product_active", docs=1, keys=1, returned=1, time_ms=0, stage="FETCH > IXSCAN", index_name="idx_partial"),
    ]
    observations = [
        IndexObservation("demo", "seminar", "large", 500_000, "active_product_lookup", "full_product_id", "idx_full", (("productId", 1),), None, 10, 100_000),
        IndexObservation("demo", "seminar", "large", 500_000, "active_product_lookup", "partial_product_active", "idx_partial", (("productId", 1),), {"isActive": True}, 8, 80_000),
    ]

    assessments = assess_hypotheses(rows, observations)

    assert {item.hypothesis_id: item.status for item in assessments} == {
        "H1": "unterstützt",
        "H2": "unterstützt",
        "H3": "unterstützt",
        "H4": "unterstützt",
    }


def test_legacy_partial_result_without_full_index_is_reported_as_mixed() -> None:
    rows = [
        _row(
            "active_product_lookup",
            "baseline_none",
            docs=500_000,
            keys=0,
            returned=1,
            time_ms=140,
            stage="COLLSCAN",
        ),
        _row(
            "active_product_lookup",
            "partial_product_active",
            docs=1,
            keys=1,
            returned=1,
            time_ms=0,
            stage="FETCH > IXSCAN",
            index_name="idx_partial",
        ),
    ]

    h4 = next(item for item in assess_hypotheses(rows, []) if item.hypothesis_id == "H4")

    assert h4.status == "gemischt"
    assert "nicht erhoben" in h4.evidence


def test_h1_rejects_a_single_structurally_bad_repetition() -> None:
    rows = [
        _row(
            "standard_category_filter",
            "baseline_none",
            docs=500_000,
            keys=0,
            returned=90_000,
            time_ms=110,
            stage="COLLSCAN",
        ),
        *[
            _row(
                "standard_category_filter",
                "single_category",
                docs=docs,
                keys=90_000,
                returned=90_000,
                time_ms=60,
                stage="FETCH > IXSCAN",
                index_name="idx_category",
            )
            for docs in (90_000, 90_000, 90_000, 90_000, 500_000)
        ],
    ]

    h1 = next(item for item in assess_hypotheses(rows, []) if item.hypothesis_id == "H1")

    assert h1.status == "nicht unterstützt"
