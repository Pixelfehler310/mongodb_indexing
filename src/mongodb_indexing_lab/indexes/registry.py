from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class IndexDefinition:
    keys: tuple[tuple[str, int], ...]
    name: str
    unique: bool = False
    partial_filter_expression: dict[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class IndexStrategy:
    name: str
    description: str
    indexes_to_create: tuple[IndexDefinition, ...]
    expected_use_cases: tuple[str, ...]


PRODUCT_ID = IndexDefinition(
    keys=(("productId", 1),),
    name="uq_product_id",
    unique=True,
)
Q1_FULL = IndexDefinition(
    keys=(("category", 1), ("isActive", 1), ("price", 1)),
    name="idx_category_active_price",
)
Q2_FULL = IndexDefinition(
    keys=(("tags", 1), ("isActive", 1)),
    name="idx_tags_active",
)
Q3_FULL = IndexDefinition(
    keys=(("brand", 1), ("category", 1), ("isActive", 1), ("price", 1)),
    name="idx_brand_category_active_price",
)
Q1_PARTIAL = IndexDefinition(
    keys=(("category", 1), ("price", 1)),
    name="idx_active_category_price",
    partial_filter_expression={"isActive": True},
)
Q2_LEAN = IndexDefinition(keys=(("tags", 1),), name="idx_tags")


def _build_registry() -> dict[str, IndexStrategy]:
    read_scenarios = (
        "q1_narrow",
        "q1_broad",
        "q2_common",
        "q2_rare",
        "q3_common",
        "q3_rare",
        "q4_product_lookup",
    )
    return {
        "B": IndexStrategy(
            name="B",
            description="Baseline with only _id and the common unique productId index.",
            indexes_to_create=(PRODUCT_ID,),
            expected_use_cases=read_scenarios,
        ),
        "L": IndexStrategy(
            name="L",
            description="Query-local indexes dedicated to Q1, Q2, and Q3.",
            indexes_to_create=(PRODUCT_ID, Q1_FULL, Q2_FULL, Q3_FULL),
            expected_use_cases=read_scenarios,
        ),
        "W1": IndexStrategy(
            name="W1",
            description="Workload set reusing Q1 support for Q3.",
            indexes_to_create=(PRODUCT_ID, Q1_FULL, Q2_FULL),
            expected_use_cases=read_scenarios,
        ),
        "W2": IndexStrategy(
            name="W2",
            description="Lean workload set with partial Q1 and residual Q2 filtering.",
            indexes_to_create=(PRODUCT_ID, Q1_PARTIAL, Q2_LEAN),
            expected_use_cases=read_scenarios,
        ),
    }


REGISTRY = _build_registry()


def list_strategies() -> list[IndexStrategy]:
    return [REGISTRY[name] for name in ("B", "L", "W1", "W2")]


def get_strategy(name: str) -> IndexStrategy:
    try:
        return REGISTRY[name]
    except KeyError as exc:
        supported = ", ".join(REGISTRY)
        raise ValueError(f"Unknown strategy '{name}'. Supported strategies: {supported}") from exc
