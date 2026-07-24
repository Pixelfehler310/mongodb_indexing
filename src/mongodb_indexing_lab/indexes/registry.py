from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class IndexDefinition:
    keys: tuple[tuple[str, int], ...]
    name: str
    partial_filter_expression: dict[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class IndexStrategy:
    name: str
    description: str
    indexes_to_create: tuple[IndexDefinition, ...]
    expected_use_cases: tuple[str, ...]


def _build_registry() -> dict[str, IndexStrategy]:
    return {
        "baseline_none": IndexStrategy(
            name="baseline_none",
            description="No custom index, only the default _id index remains.",
            indexes_to_create=(),
            expected_use_cases=("All baseline comparisons",),
        ),
        "single_category": IndexStrategy(
            name="single_category",
            description="Single field index on category.",
            indexes_to_create=(
                IndexDefinition(
                    keys=(("category", 1),),
                    name="idx_category",
                ),
            ),
            expected_use_cases=("standard_category_filter",),
        ),
        "compound_bad_sort_first": IndexStrategy(
            name="compound_bad_sort_first",
            description="Intentionally poor compound index ordering for Scenario B.",
            indexes_to_create=(
                IndexDefinition(
                    keys=(("price", -1), ("category", 1), ("isActive", 1)),
                    name="idx_price_category_active_bad",
                ),
            ),
            expected_use_cases=("shop_filter_sort",),
        ),
        "compound_esr": IndexStrategy(
            name="compound_esr",
            description="ESR-aligned compound index for category, active flag, and price sort.",
            indexes_to_create=(
                IndexDefinition(
                    keys=(("category", 1), ("isActive", 1), ("price", -1)),
                    name="idx_category_active_price_desc",
                ),
            ),
            expected_use_cases=("shop_filter_sort",),
        ),
        "full_product_id": IndexStrategy(
            name="full_product_id",
            description="Complete productId index used as the control for the partial index.",
            indexes_to_create=(
                IndexDefinition(
                    keys=(("productId", 1),),
                    name="idx_product_id_full",
                ),
            ),
            expected_use_cases=("active_product_lookup",),
        ),
        "multikey_tags": IndexStrategy(
            name="multikey_tags",
            description="Multikey index on the tags array.",
            indexes_to_create=(
                IndexDefinition(
                    keys=(("tags", 1),),
                    name="idx_tags",
                ),
            ),
            expected_use_cases=("tag_search", "tag_search_selective"),
        ),
        "partial_product_active": IndexStrategy(
            name="partial_product_active",
            description="Partial index on productId for active products only.",
            indexes_to_create=(
                IndexDefinition(
                    keys=(("productId", 1),),
                    name="idx_product_id_active_only",
                    partial_filter_expression={"isActive": True},
                ),
            ),
            expected_use_cases=("active_product_lookup",),
        ),
    }


REGISTRY = _build_registry()


def list_strategies() -> list[IndexStrategy]:
    return [REGISTRY[name] for name in sorted(REGISTRY)]


def get_strategy(name: str) -> IndexStrategy:
    try:
        return REGISTRY[name]
    except KeyError as exc:
        supported = ", ".join(sorted(REGISTRY))
        raise ValueError(f"Unknown strategy '{name}'. Supported strategies: {supported}") from exc
