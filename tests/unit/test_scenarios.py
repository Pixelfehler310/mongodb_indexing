from mongodb_indexing_lab.scenarios.queries import (
    ScenarioContext,
    shop_filter_sort,
    standard_category_filter,
    tag_search,
    tag_search_selective,
)
from mongodb_indexing_lab.scenarios.registry import get_scenario


def test_standard_category_filter_query_shape() -> None:
    query = standard_category_filter()

    assert query.filter == {"category": "Sports"}
    assert query.sort == []


def test_shop_filter_sort_query_shape() -> None:
    query = shop_filter_sort()

    assert query.filter == {"category": "Electronics", "isActive": True}
    assert query.sort == [("price", -1)]


def test_tag_search_query_shape() -> None:
    query = tag_search()

    assert query.filter == {"tags": "outdoor"}


def test_selective_tag_search_uses_less_common_tag() -> None:
    query = tag_search_selective()

    assert query.filter == {"tags": "limited"}


def test_active_product_lookup_uses_pre_resolved_active_product_id() -> None:
    context = ScenarioContext(active_product_id="abc-123")
    scenario = get_scenario("active_product_lookup")
    query = scenario.build(context)

    assert query.filter == {"productId": "abc-123", "isActive": True}
    assert "full_product_id" in scenario.compatible_strategies
