from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class PreparedQuery:
    filter: dict[str, Any]
    sort: list[tuple[str, int]] = field(default_factory=list)
    limit: int | None = None
    projection: dict[str, int] | None = None


@dataclass(frozen=True, slots=True)
class ScenarioContext:
    active_product_id: str | None = None


def q1_price_range(lower: int, upper: int) -> PreparedQuery:
    return PreparedQuery(
        filter={
            "category": "Electronics",
            "isActive": True,
            "price": {"$gte": lower, "$lte": upper},
        },
        sort=[("price", 1)],
        limit=24,
    )


def q2_tag(tag: str) -> PreparedQuery:
    return PreparedQuery(filter={"tags": tag, "isActive": True}, limit=24)


def q3_brand(brand: str) -> PreparedQuery:
    return PreparedQuery(
        filter={"brand": brand, "category": "Electronics", "isActive": True},
        sort=[("price", 1)],
        limit=24,
    )


def q4_product_lookup(context: ScenarioContext) -> PreparedQuery:
    if not context.active_product_id:
        raise RuntimeError("Scenario 'q4_product_lookup' requires a resolved product id.")
    return PreparedQuery(filter={"productId": context.active_product_id}, limit=1)
