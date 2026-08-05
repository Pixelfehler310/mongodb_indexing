from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from typing import Any

from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.data.distributions import resolve_scale_document_count
from mongodb_indexing_lab.data.factory import ProductFactory
from mongodb_indexing_lab.db.client import get_collection, get_mongo_client
from mongodb_indexing_lab.db.reset import drop_benchmark_database


@dataclass(slots=True)
class SeedResult:
    scale_name: str
    document_count: int
    active_count: int
    inactive_count: int
    category_counts: dict[str, int]
    tag_counts: dict[str, int]
    brand_counts: dict[str, int]
    selected_active_product_id: str
    write_product_ids: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def seed_dataset(
    settings: Settings,
    *,
    scale_name: str,
    reset_database: bool = False,
    document_count: int | None = None,
) -> SeedResult:
    client = get_mongo_client(settings)
    try:
        if reset_database:
            drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        return seed_collection(
            collection,
            settings,
            scale_name=scale_name,
            document_count=document_count,
        )
    finally:
        client.close()


def seed_collection(
    collection: Any,
    settings: Settings,
    *,
    scale_name: str,
    document_count: int | None = None,
) -> SeedResult:
    target_count = document_count or resolve_scale_document_count(scale_name)
    factory = ProductFactory(settings.random_seed)
    active_count = 0
    selected_active_product_id: str | None = None
    category_counts: Counter[str] = Counter()
    tag_counts: Counter[str] = Counter()
    brand_counts: Counter[str] = Counter()
    write_product_ids: list[str] = []
    buffer: list[dict[str, object]] = []

    for document in factory.iter_products(target_count):
        active_count += 1 if document["isActive"] else 0
        if document["isActive"] and selected_active_product_id is None:
            selected_active_product_id = str(document["productId"])
        category_counts.update([str(document["category"])])
        tag_counts.update([str(tag) for tag in document["tags"]])
        brand_counts.update([str(document["brand"])])
        if len(write_product_ids) < 100:
            write_product_ids.append(str(document["productId"]))
        buffer.append(document)
        if len(buffer) >= settings.insert_batch_size:
            collection.insert_many(buffer, ordered=False)
            buffer.clear()

    if buffer:
        collection.insert_many(buffer, ordered=False)

    if selected_active_product_id is None:
        raise RuntimeError("Generated dataset does not contain an active product.")

    return SeedResult(
        scale_name=scale_name,
        document_count=target_count,
        active_count=active_count,
        inactive_count=target_count - active_count,
        category_counts=dict(sorted(category_counts.items())),
        tag_counts=dict(tag_counts.most_common()),
        brand_counts=dict(brand_counts.most_common()),
        selected_active_product_id=selected_active_product_id,
        write_product_ids=tuple(write_product_ids),
    )


def format_seed_summary(result: SeedResult) -> str:
    top_tags = ", ".join(
        f"{tag}={count}" for tag, count in list(result.tag_counts.items())[:5]
    )
    category_summary = ", ".join(
        f"{category}={count}" for category, count in result.category_counts.items()
    )
    brand_summary = (
        f"Northstar={result.brand_counts.get('Northstar', 0)}, "
        f"Summit={result.brand_counts.get('Summit', 0)}"
    )
    return (
        f"Seeded scale '{result.scale_name}' with {result.document_count} documents\n"
        f"Active={result.active_count}, Inactive={result.inactive_count}\n"
        f"Categories: {category_summary}\n"
        f"Brand selectivity: {brand_summary}\n"
        f"Top tags: {top_tags}"
    )
