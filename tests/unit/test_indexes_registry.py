from mongodb_indexing_lab.indexes.registry import get_strategy, list_strategies


def test_index_registry_contains_expected_strategy_names() -> None:
    strategy_names = [strategy.name for strategy in list_strategies()]

    assert strategy_names == [
        "baseline_none",
        "compound_bad_sort_first",
        "compound_esr",
        "full_product_id",
        "multikey_tags",
        "partial_product_active",
        "single_category",
    ]


def test_compound_esr_index_uses_equality_fields_before_sort() -> None:
    strategy = get_strategy("compound_esr")

    assert strategy.indexes_to_create[0].keys == (
        ("category", 1),
        ("isActive", 1),
        ("price", -1),
    )


def test_full_product_id_index_has_no_partial_filter() -> None:
    strategy = get_strategy("full_product_id")

    assert strategy.indexes_to_create[0].keys == (("productId", 1),)
    assert strategy.indexes_to_create[0].partial_filter_expression is None


def test_multikey_strategy_declares_both_tag_scenarios() -> None:
    strategy = get_strategy("multikey_tags")

    assert strategy.expected_use_cases == ("tag_search", "tag_search_selective")
