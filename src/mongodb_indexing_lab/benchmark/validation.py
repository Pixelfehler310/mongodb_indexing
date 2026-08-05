from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Any

from mongodb_indexing_lab.scenarios.queries import PreparedQuery


@dataclass(frozen=True, slots=True)
class ResultSetSignature:
    count: int
    sha256: str


def calculate_result_set_signature(
    collection: Any,
    prepared_query: PreparedQuery,
) -> ResultSetSignature:
    """Execute a query and fingerprint the unordered set of returned product IDs."""
    cursor = collection.find(prepared_query.filter, {"_id": 0, "productId": 1})
    if prepared_query.sort:
        cursor = cursor.sort(prepared_query.sort)
    if prepared_query.limit is not None:
        cursor = cursor.limit(prepared_query.limit)

    document_ids = sorted(str(document["productId"]) for document in cursor)
    digest = sha256()
    for document_id in document_ids:
        encoded = document_id.encode("utf-8")
        digest.update(len(encoded).to_bytes(8, byteorder="big"))
        digest.update(encoded)
    return ResultSetSignature(count=len(document_ids), sha256=digest.hexdigest())
