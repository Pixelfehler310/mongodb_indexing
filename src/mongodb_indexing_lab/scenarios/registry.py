from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from mongodb_indexing_lab.scenarios.queries import (
    PreparedQuery,
    ScenarioContext,
    active_product_lookup,
    shop_filter_sort,
    standard_category_filter,
    tag_search,
    tag_search_selective,
)


ScenarioBuilder = Callable[[ScenarioContext], PreparedQuery]


@dataclass(frozen=True, slots=True)
class QueryScenario:
    name: str
    description: str
    compatible_strategies: tuple[str, ...]
    builder: ScenarioBuilder

    def build(self, context: ScenarioContext | None = None) -> PreparedQuery:
        return self.builder(context or ScenarioContext())


def _no_collection(builder: Callable[[], PreparedQuery]) -> ScenarioBuilder:
    def wrapper(_: ScenarioContext) -> PreparedQuery:
        return builder()

    return wrapper


def _build_registry() -> dict[str, QueryScenario]:
    return {
        "standard_category_filter": QueryScenario(
            name="standard_category_filter",
            description="Find all products in the Sports category.",
            compatible_strategies=("baseline_none", "single_category"),
            builder=_no_collection(standard_category_filter),
        ),
        "shop_filter_sort": QueryScenario(
            name="shop_filter_sort",
            description="Filter electronics products that are active and sort by price descending.",
            compatible_strategies=(
                "baseline_none",
                "compound_bad_sort_first",
                "compound_esr",
            ),
            builder=_no_collection(shop_filter_sort),
        ),
        "tag_search": QueryScenario(
            name="tag_search",
            description="Find all products tagged with outdoor.",
            compatible_strategies=("baseline_none", "multikey_tags"),
            builder=_no_collection(tag_search),
        ),
        "tag_search_selective": QueryScenario(
            name="tag_search_selective",
            description="Find all products tagged with the more selective limited tag.",
            compatible_strategies=("baseline_none", "multikey_tags"),
            builder=_no_collection(tag_search_selective),
        ),
        "active_product_lookup": QueryScenario(
            name="active_product_lookup",
            description="Look up one active product by productId while preserving partial-index eligibility.",
            compatible_strategies=(
                "baseline_none",
                "full_product_id",
                "partial_product_active",
            ),
            builder=active_product_lookup,
        ),
    }


REGISTRY = _build_registry()


def list_scenarios() -> list[QueryScenario]:
    return [REGISTRY[name] for name in sorted(REGISTRY)]


def get_scenario(name: str) -> QueryScenario:
    try:
        return REGISTRY[name]
    except KeyError as exc:
        supported = ", ".join(sorted(REGISTRY))
        raise ValueError(f"Unknown scenario '{name}'. Supported scenarios: {supported}") from exc
