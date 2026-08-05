from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
import random
import uuid

from mongodb_indexing_lab.data.distributions import (
    BRANDS,
    BRAND_WEIGHTS,
    CATEGORIES,
    CATEGORY_WEIGHTS,
    TAG_POOL,
    TAG_WEIGHTS,
    TITLE_ADJECTIVES,
)


@dataclass(slots=True)
class ProductFactory:
    seed: int
    _random: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._random = random.Random(self.seed)

    def build_product(self, index: int) -> dict[str, object]:
        category = self._weighted_choice(CATEGORIES, CATEGORY_WEIGHTS)
        brand = self._weighted_choice(BRANDS, BRAND_WEIGHTS)
        adjective = self._random.choice(TITLE_ADJECTIVES)
        product_id = str(uuid.UUID(int=self._random.getrandbits(128), version=4))
        price = round(self._random.uniform(5.0, 999.0), 2)
        tags = self._sample_tags()
        is_active = self._random.random() < 0.8
        weight = round(self._random.uniform(0.1, 25.0), 2)
        stock = self._random.randint(0, 500)
        created_at = datetime(2024, 1, 1, tzinfo=UTC) + timedelta(
            minutes=(index * 7) + self._random.randint(0, 120)
        )
        return {
            "productId": product_id,
            "title": f"{brand} {adjective} {category} Item {index:06d}",
            "brand": brand,
            "category": category,
            "price": price,
            "stock": stock,
            "tags": tags,
            "isActive": is_active,
            "specifications": {
                "brand": brand,
                "weight": weight,
            },
            "createdAt": created_at,
        }

    def iter_products(self, count: int):
        for index in range(count):
            yield self.build_product(index)

    def _weighted_choice(self, values: tuple[str, ...], weights: dict[str, float]) -> str:
        return self._random.choices(values, weights=[weights[value] for value in values], k=1)[0]

    def _sample_tags(self) -> list[str]:
        tag_count = self._random.randint(1, 5)
        selected: list[str] = []
        while len(selected) < tag_count:
            candidate = self._weighted_choice(TAG_POOL, TAG_WEIGHTS)
            if candidate not in selected:
                selected.append(candidate)
        return selected
