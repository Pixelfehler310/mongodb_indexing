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


def standard_category_filter() -> PreparedQuery:
    return PreparedQuery(filter={"category": "Sports"})


def shop_filter_sort() -> PreparedQuery:
    return PreparedQuery(
        filter={"category": "Electronics", "isActive": True},
        sort=[("price", -1)],
    )


def tag_search() -> PreparedQuery:
    return PreparedQuery(filter={"tags": "outdoor"})


def tag_search_selective() -> PreparedQuery:
    return PreparedQuery(filter={"tags": "limited"})


def active_product_lookup(context: ScenarioContext) -> PreparedQuery:
    if not context.active_product_id:
        raise RuntimeError("Scenario 'active_product_lookup' requires a resolved active product id.")
    return PreparedQuery(filter={"productId": context.active_product_id, "isActive": True})
