from pathlib import Path

import pytest

from mongodb_indexing_lab.benchmark.artifacts import write_json
from mongodb_indexing_lab.benchmark.explain import parse_explain_metrics, run_explain
from mongodb_indexing_lab.benchmark.validation import calculate_result_set_signature
from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.data.seed import seed_collection
from mongodb_indexing_lab.db.client import get_collection, get_mongo_client
from mongodb_indexing_lab.db.reset import drop_benchmark_database
from mongodb_indexing_lab.indexes.manager import apply_strategy_measured, list_collection_indexes
from mongodb_indexing_lab.indexes.registry import get_strategy, list_strategies
from mongodb_indexing_lab.scenarios.queries import PreparedQuery, ScenarioContext
from mongodb_indexing_lab.scenarios.registry import list_scenarios


@pytest.mark.integration
def test_full_index_sets_are_created_verified_and_measured() -> None:
    settings = Settings(database_name="mongodb_indexing_lab_integration")
    client = get_mongo_client(settings)
    try:
        drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        collection.insert_many(
            [
                {"productId": "active", "isActive": True, "category": "Electronics", "price": 120, "tags": ["outdoor"], "brand": "Northstar"},
                {"productId": "inactive", "isActive": False, "category": "Books", "price": 20, "tags": ["limited"], "brand": "Summit"},
            ]
        )

        for strategy in list_strategies():
            name = strategy.name
            application = apply_strategy_measured(collection, name)
            assert len(application.indexes) == len(strategy.indexes_to_create)
            assert application.total_size_bytes > 0
            actual = {index["name"]: index for index in list_collection_indexes(collection)}
            assert set(actual) == {"_id_", *(item.name for item in strategy.indexes_to_create)}
            for expected in strategy.indexes_to_create:
                assert tuple(actual[expected.name]["key"].items()) == expected.keys
                assert bool(actual[expected.name].get("unique")) is expected.unique
                assert actual[expected.name].get("partialFilterExpression") == (
                    expected.partial_filter_expression
                )
    finally:
        drop_benchmark_database(client, settings)
        client.close()


@pytest.mark.integration
def test_every_read_scenario_runs_for_every_set_and_partial_eligibility_is_enforced(
    tmp_path: Path,
) -> None:
    settings = Settings(database_name="mongodb_indexing_lab_integration")
    client = get_mongo_client(settings)
    try:
        drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        seed = seed_collection(collection, settings, scale_name="integration", document_count=500)
        context = ScenarioContext(active_product_id=seed.selected_active_product_id)
        expected_signatures = {}
        for strategy in list_strategies():
            apply_strategy_measured(collection, strategy.name)
            for scenario in list_scenarios():
                query = scenario.build(context)
                signature = calculate_result_set_signature(collection, query)
                expected_signatures.setdefault(scenario.name, signature)
                assert signature == expected_signatures[scenario.name]
                explain = run_explain(collection, query)
                write_json(tmp_path / strategy.name / f"{scenario.name}.json", explain)

        assert len(list(tmp_path.rglob("*.json"))) == 28

        apply_strategy_measured(collection, "W2")
        eligible = parse_explain_metrics(
            run_explain(collection, list_scenarios()[1].build(context))
        )
        ineligible = parse_explain_metrics(
            run_explain(
                collection,
                PreparedQuery(
                    filter={
                        "category": "Electronics",
                        "price": {"$gte": 100, "$lte": 150},
                    },
                    sort=[("price", 1)],
                    limit=24,
                ),
            )
        )
        assert eligible["index_name_used"] == get_strategy("W2").indexes_to_create[1].name
        assert ineligible["index_name_used"] != "idx_active_category_price"
    finally:
        drop_benchmark_database(client, settings)
        client.close()


@pytest.mark.integration
def test_index_sets_preserve_results_and_change_plan_structure() -> None:
    settings = Settings(database_name="mongodb_indexing_lab_integration")
    client = get_mongo_client(settings)
    try:
        drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        collection.insert_many(
            [
                {"productId": "active", "isActive": True, "category": "Electronics", "price": 120},
                {"productId": "other", "isActive": False, "category": "Books", "price": 20},
            ]
        )
        query = PreparedQuery(
            filter={"category": "Electronics", "isActive": True, "price": {"$gte": 100, "$lte": 150}},
            sort=[("price", 1)],
            limit=24,
        )

        apply_strategy_measured(collection, "B")
        baseline_signature = calculate_result_set_signature(collection, query)
        baseline_plan = parse_explain_metrics(run_explain(collection, query))
        apply_strategy_measured(collection, "W2")
        indexed_signature = calculate_result_set_signature(collection, query)
        indexed_plan = parse_explain_metrics(run_explain(collection, query))

        assert indexed_signature == baseline_signature
        assert "COLLSCAN" in baseline_plan["winning_stage_summary"]
        assert "IXSCAN" in indexed_plan["winning_stage_summary"]
    finally:
        drop_benchmark_database(client, settings)
        client.close()
