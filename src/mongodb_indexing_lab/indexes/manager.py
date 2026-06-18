from __future__ import annotations

from typing import Any

from mongodb_indexing_lab.indexes.registry import IndexStrategy, get_strategy


def drop_custom_indexes(collection: Any) -> None:
    try:
        collection.drop_indexes()
    except Exception:
        return


def apply_strategy(collection: Any, strategy_name: str) -> IndexStrategy:
    strategy = get_strategy(strategy_name)
    drop_custom_indexes(collection)
    for index_definition in strategy.indexes_to_create:
        kwargs = {"name": index_definition.name}
        if index_definition.partial_filter_expression:
            kwargs["partialFilterExpression"] = index_definition.partial_filter_expression
        collection.create_index(list(index_definition.keys), **kwargs)
    return strategy


def list_collection_indexes(collection: Any) -> list[dict[str, Any]]:
    return [dict(index) for index in collection.list_indexes()]
