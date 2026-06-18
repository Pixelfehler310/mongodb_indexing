from mongodb_indexing_lab.indexes.registry import get_strategy, list_strategies


def test_index_registry_contains_expected_strategy_names() -> None:
    strategy_names = [strategy.name for strategy in list_strategies()]

    assert strategy_names == [
        "baseline_none",
        "compound_bad_sort_first",
        "compound_esr",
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
