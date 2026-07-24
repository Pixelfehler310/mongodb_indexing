from __future__ import annotations

from dataclasses import dataclass


SCENARIO_STRATEGY_MATRIX = {
    "standard_category_filter": ["baseline_none", "single_category"],
    "shop_filter_sort": ["baseline_none", "compound_bad_sort_first", "compound_esr"],
    "tag_search": ["baseline_none", "multikey_tags"],
    "tag_search_selective": ["baseline_none", "multikey_tags"],
    "active_product_lookup": [
        "baseline_none",
        "full_product_id",
        "partial_product_active",
    ],
}


@dataclass(frozen=True, slots=True)
class RunProfile:
    name: str
    scales: dict[str, int]
    warmups: int
    repetitions: int
    reset_database: bool
    generate_charts: bool
    include_raw_explain: bool
    clear_plan_cache_between_strategies: bool = False
    collect_collection_stats: bool = False


def _build_registry() -> dict[str, RunProfile]:
    return {
        "smoke": RunProfile(
            name="smoke",
            scales={"tiny": 1_000},
            warmups=0,
            repetitions=1,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
        ),
        "dev": RunProfile(
            name="dev",
            scales={"small": 10_000},
            warmups=1,
            repetitions=3,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
        ),
        "seminar": RunProfile(
            name="seminar",
            scales={"small": 10_000, "medium": 100_000, "large": 500_000},
            warmups=2,
            repetitions=5,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
            clear_plan_cache_between_strategies=True,
        ),
        "full": RunProfile(
            name="full",
            scales={"small": 10_000, "medium": 100_000, "large": 500_000},
            warmups=3,
            repetitions=10,
            reset_database=True,
            generate_charts=True,
            include_raw_explain=True,
            clear_plan_cache_between_strategies=True,
            collect_collection_stats=True,
        ),
        "ci": RunProfile(
            name="ci",
            scales={"tiny": 500},
            warmups=0,
            repetitions=1,
            reset_database=True,
            generate_charts=False,
            include_raw_explain=True,
        ),
    }


REGISTRY = _build_registry()


def get_profile(name: str) -> RunProfile:
    try:
        return REGISTRY[name]
    except KeyError as exc:
        supported = ", ".join(sorted(REGISTRY))
        raise ValueError(f"Unknown profile '{name}'. Supported profiles: {supported}") from exc
