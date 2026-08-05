from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any

from mongodb_indexing_lab.indexes.registry import IndexStrategy, get_strategy


@dataclass(frozen=True, slots=True)
class MeasuredIndex:
    name: str
    keys: tuple[tuple[str, int], ...]
    partial_filter_expression: dict[str, Any] | None
    unique: bool
    build_time_ms: float
    size_bytes: int


@dataclass(frozen=True, slots=True)
class StrategyApplication:
    strategy: IndexStrategy
    indexes: tuple[MeasuredIndex, ...]
    total_size_bytes: int


def drop_custom_indexes(collection: Any) -> None:
    collection.drop_indexes()


def apply_strategy(collection: Any, strategy_name: str) -> IndexStrategy:
    return _apply_strategy(collection, strategy_name, measure=False).strategy


def apply_strategy_measured(collection: Any, strategy_name: str) -> StrategyApplication:
    return _apply_strategy(collection, strategy_name, measure=True)


def _apply_strategy(
    collection: Any,
    strategy_name: str,
    *,
    measure: bool,
) -> StrategyApplication:
    strategy = get_strategy(strategy_name)
    drop_custom_indexes(collection)
    build_times: dict[str, float] = {}
    for index_definition in strategy.indexes_to_create:
        kwargs = {"name": index_definition.name, "unique": index_definition.unique}
        if index_definition.partial_filter_expression:
            kwargs["partialFilterExpression"] = index_definition.partial_filter_expression
        started_at = perf_counter()
        collection.create_index(list(index_definition.keys), **kwargs)
        build_times[index_definition.name] = (perf_counter() - started_at) * 1_000

    actual_indexes = list_collection_indexes(collection)
    _verify_indexes(strategy, actual_indexes)
    index_sizes: dict[str, int] = {}
    if measure:
        stats = collection.database.command({"collStats": collection.name})
        index_sizes = {
            str(name): int(size)
            for name, size in stats.get("indexSizes", {}).items()
        }
        missing_sizes = {
            definition.name
            for definition in strategy.indexes_to_create
            if definition.name not in index_sizes
        }
        if missing_sizes:
            raise RuntimeError(
                f"MongoDB did not report sizes for indexes {sorted(missing_sizes)} "
                f"after applying strategy '{strategy.name}'."
            )

    measured_indexes = tuple(
        MeasuredIndex(
            name=index_definition.name,
            keys=index_definition.keys,
            partial_filter_expression=index_definition.partial_filter_expression,
            unique=index_definition.unique,
            build_time_ms=build_times[index_definition.name],
            size_bytes=index_sizes[index_definition.name] if measure else 0,
        )
        for index_definition in strategy.indexes_to_create
    )
    return StrategyApplication(
        strategy=strategy,
        indexes=measured_indexes,
        total_size_bytes=sum(index_sizes.values()) if measure else 0,
    )


def list_collection_indexes(collection: Any) -> list[dict[str, Any]]:
    return [dict(index) for index in collection.list_indexes()]


def _verify_indexes(
    strategy: IndexStrategy,
    actual_indexes: list[dict[str, Any]],
) -> None:
    id_indexes = [index for index in actual_indexes if index.get("name") == "_id_"]
    if len(id_indexes) != 1 or tuple(id_indexes[0].get("key", {}).items()) != (("_id", 1),):
        raise RuntimeError(
            f"Strategy '{strategy.name}' must preserve exactly one _id_ index on _id ascending."
        )
    custom_indexes = {
        str(index.get("name")): index
        for index in actual_indexes
        if index.get("name") != "_id_"
    }
    expected_names = {definition.name for definition in strategy.indexes_to_create}
    if set(custom_indexes) != expected_names:
        raise RuntimeError(
            f"Strategy '{strategy.name}' produced indexes {sorted(custom_indexes)}; "
            f"expected {sorted(expected_names)}."
        )

    for definition in strategy.indexes_to_create:
        actual = custom_indexes[definition.name]
        actual_keys = tuple((str(key), int(direction)) for key, direction in actual["key"].items())
        if actual_keys != definition.keys:
            raise RuntimeError(
                f"Index '{definition.name}' has keys {actual_keys}; expected {definition.keys}."
            )
        actual_partial = actual.get("partialFilterExpression")
        if actual_partial != definition.partial_filter_expression:
            raise RuntimeError(
                f"Index '{definition.name}' has partial filter {actual_partial}; "
                f"expected {definition.partial_filter_expression}."
            )
        actual_unique = bool(actual.get("unique", False))
        if actual_unique != definition.unique:
            raise RuntimeError(
                f"Index '{definition.name}' has unique={actual_unique}; "
                f"expected unique={definition.unique}."
            )
