import pytest

from mongodb_indexing_lab.scenarios.queries import ScenarioContext
from mongodb_indexing_lab.scenarios.registry import get_scenario, list_scenarios


@pytest.mark.parametrize(
    ("name", "expected_filter", "expected_sort", "expected_limit"),
    [
        (
            "q1_narrow",
            {
                "category": "Electronics",
                "isActive": True,
                "price": {"$gte": 100, "$lte": 150},
            },
            [("price", 1)],
            24,
        ),
        (
            "q1_broad",
            {
                "category": "Electronics",
                "isActive": True,
                "price": {"$gte": 100, "$lte": 900},
            },
            [("price", 1)],
            24,
        ),
        ("q2_common", {"tags": "outdoor", "isActive": True}, [], 24),
        ("q2_rare", {"tags": "limited", "isActive": True}, [], 24),
        (
            "q3_common",
            {"brand": "Northstar", "category": "Electronics", "isActive": True},
            [("price", 1)],
            24,
        ),
        (
            "q3_rare",
            {"brand": "Summit", "category": "Electronics", "isActive": True},
            [("price", 1)],
            24,
        ),
    ],
)
def test_read_scenarios_match_frozen_query_shapes(
    name, expected_filter, expected_sort, expected_limit
) -> None:
    query = get_scenario(name).build()

    assert query.filter == expected_filter
    assert query.sort == expected_sort
    assert query.limit == expected_limit


def test_q4_uses_exact_pre_resolved_product_id() -> None:
    query = get_scenario("q4_product_lookup").build(
        ScenarioContext(active_product_id="abc-123")
    )

    assert query.filter == {"productId": "abc-123"}
    assert query.limit == 1


def test_registry_contains_exactly_the_frozen_read_variants() -> None:
    assert [scenario.name for scenario in list_scenarios()] == [
        "q1_broad",
        "q1_narrow",
        "q2_common",
        "q2_rare",
        "q3_common",
        "q3_rare",
        "q4_product_lookup",
    ]
