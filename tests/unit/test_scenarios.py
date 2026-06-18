from mongodb_indexing_lab.scenarios.queries import shop_filter_sort, standard_category_filter, tag_search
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


def test_active_product_lookup_only_selects_active_product_ids() -> None:
    class CollectionStub:
        def find_one(self, filter, sort, projection):
            assert filter == {"isActive": True}
            return {"productId": "abc-123"}

    query = get_scenario("active_product_lookup").build(CollectionStub())

    assert query.filter == {"productId": "abc-123", "isActive": True}
