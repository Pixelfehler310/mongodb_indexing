from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class PreparedQuery:
    filter: dict[str, Any]
    sort: list[tuple[str, int]] = field(default_factory=list)
    limit: int | None = None
    projection: dict[str, int] | None = None


def standard_category_filter() -> PreparedQuery:
    return PreparedQuery(filter={"category": "Sports"})


def shop_filter_sort() -> PreparedQuery:
    return PreparedQuery(
        filter={"category": "Electronics", "isActive": True},
        sort=[("price", -1)],
    )


def tag_search() -> PreparedQuery:
    return PreparedQuery(filter={"tags": "outdoor"})


def active_product_lookup(collection: Any) -> PreparedQuery:
    document = collection.find_one(
        {"isActive": True},
        sort=[("productId", 1)],
        projection={"_id": 0, "productId": 1},
    )
    if not document or "productId" not in document:
        raise RuntimeError("Scenario 'active_product_lookup' requires at least one active product.")
    return PreparedQuery(filter={"productId": document["productId"], "isActive": True})
