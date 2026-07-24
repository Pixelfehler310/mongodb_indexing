from mongodb_indexing_lab.benchmark.profiles import SCENARIO_STRATEGY_MATRIX


def test_seminar_matrix_contains_twelve_focused_comparisons() -> None:
    assert SCENARIO_STRATEGY_MATRIX["tag_search_selective"] == [
        "baseline_none",
        "multikey_tags",
    ]
    assert SCENARIO_STRATEGY_MATRIX["active_product_lookup"] == [
        "baseline_none",
        "full_product_id",
        "partial_product_active",
    ]
    assert sum(len(strategies) for strategies in SCENARIO_STRATEGY_MATRIX.values()) == 12
