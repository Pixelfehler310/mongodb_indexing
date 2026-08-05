from __future__ import annotations

CATEGORIES = (
    "Sports",
    "Electronics",
    "Fashion",
    "Home",
    "Books",
    "Beauty",
    "Toys",
    "Automotive",
)

CATEGORY_WEIGHTS = {
    "Sports": 0.18,
    "Electronics": 0.18,
    "Fashion": 0.12,
    "Home": 0.12,
    "Books": 0.10,
    "Beauty": 0.10,
    "Toys": 0.10,
    "Automotive": 0.10,
}

TAG_POOL = (
    "outdoor",
    "premium",
    "sale",
    "new",
    "eco",
    "wireless",
    "lightweight",
    "durable",
    "popular",
    "limited",
)

TAG_WEIGHTS = {
    "outdoor": 0.22,
    "premium": 0.10,
    "sale": 0.10,
    "new": 0.09,
    "eco": 0.09,
    "wireless": 0.10,
    "lightweight": 0.08,
    "durable": 0.08,
    "popular": 0.08,
    "limited": 0.06,
}

BRANDS = (
    "Northstar",
    "Arcadia",
    "Vertex",
    "Nimbus",
    "Atlas",
    "Horizon",
    "Pioneer",
    "Summit",
)

BRAND_WEIGHTS = {
    "Northstar": 0.28,
    "Arcadia": 0.14,
    "Vertex": 0.14,
    "Nimbus": 0.12,
    "Atlas": 0.10,
    "Horizon": 0.09,
    "Pioneer": 0.08,
    "Summit": 0.05,
}

TITLE_ADJECTIVES = (
    "Essential",
    "Prime",
    "Advance",
    "Core",
    "Select",
    "Flex",
    "Ultra",
    "Trail",
)

SCALE_PRESETS = {
    "tiny": 1_000,
    "small": 10_000,
    "medium": 100_000,
    "large": 500_000,
}


def resolve_scale_document_count(scale_name: str) -> int:
    try:
        return SCALE_PRESETS[scale_name]
    except KeyError as exc:
        supported = ", ".join(sorted(SCALE_PRESETS))
        raise ValueError(f"Unknown scale '{scale_name}'. Supported scales: {supported}") from exc
