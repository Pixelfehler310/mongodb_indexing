from mongodb_indexing_lab.indexes.registry import get_strategy, list_strategies


def test_registry_contains_the_four_frozen_full_index_sets() -> None:
    assert [strategy.name for strategy in list_strategies()] == ["B", "L", "W1", "W2"]


def test_every_set_contains_the_unique_product_id_index() -> None:
    for strategy in list_strategies():
        product_id = strategy.indexes_to_create[0]
        assert product_id.keys == (("productId", 1),)
        assert product_id.unique is True


def test_local_set_has_one_dedicated_index_for_each_read_family() -> None:
    strategy = get_strategy("L")

    assert [index.keys for index in strategy.indexes_to_create[1:]] == [
        (("category", 1), ("isActive", 1), ("price", 1)),
        (("tags", 1), ("isActive", 1)),
        (("brand", 1), ("category", 1), ("isActive", 1), ("price", 1)),
    ]


def test_w2_uses_partial_q1_index_and_residual_q2_filter() -> None:
    strategy = get_strategy("W2")

    assert strategy.indexes_to_create[1].keys == (("category", 1), ("price", 1))
    assert strategy.indexes_to_create[1].partial_filter_expression == {"isActive": True}
    assert strategy.indexes_to_create[2].keys == (("tags", 1),)
