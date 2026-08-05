from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any

from mongodb_indexing_lab.scenarios.queries import PreparedQuery


@dataclass(frozen=True, slots=True)
class LatencyObservation:
    elapsed_ms: float
    result_count: int


@dataclass(frozen=True, slots=True)
class WriteObservation:
    elapsed_ms: float
    affected_count: int


def measure_query_latency(collection: Any, query: PreparedQuery) -> LatencyObservation:
    started_at = perf_counter()
    cursor = collection.find(query.filter, query.projection)
    if query.sort:
        cursor = cursor.sort(query.sort)
    if query.limit is not None:
        cursor = cursor.limit(query.limit)
    result_count = sum(1 for _ in cursor)
    return LatencyObservation(
        elapsed_ms=(perf_counter() - started_at) * 1_000,
        result_count=result_count,
    )


def measure_write_operation(
    collection: Any,
    operation: str,
    *,
    documents: list[dict[str, Any]] | None = None,
    product_ids: tuple[str, ...] = (),
) -> WriteObservation:
    if operation == "w1_insert":
        if not documents:
            raise ValueError("w1_insert requires a non-empty document batch.")
        started_at = perf_counter()
        result = collection.insert_many(documents, ordered=False)
        elapsed_ms = (perf_counter() - started_at) * 1_000
        ids = [str(document["productId"]) for document in documents]
        collection.delete_many({"productId": {"$in": ids}})
        return WriteObservation(elapsed_ms, len(result.inserted_ids))

    fields = {
        "w2a_stock_update": "stock",
        "w2b_price_update": "price",
    }
    try:
        field = fields[operation]
    except KeyError as exc:
        raise ValueError(f"Unknown write operation '{operation}'.") from exc
    if not product_ids:
        raise ValueError(f"{operation} requires product ids.")
    query_filter = {"productId": {"$in": list(product_ids)}}
    started_at = perf_counter()
    result = collection.update_many(query_filter, {"$inc": {field: 1}})
    elapsed_ms = (perf_counter() - started_at) * 1_000
    collection.update_many(query_filter, {"$inc": {field: -1}})
    return WriteObservation(elapsed_ms, int(result.modified_count))
