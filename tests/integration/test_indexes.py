import pytest

from mongodb_indexing_lab.benchmark.explain import parse_explain_metrics, run_explain
from mongodb_indexing_lab.benchmark.validation import calculate_result_set_signature
from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.db.client import get_collection, get_mongo_client
from mongodb_indexing_lab.db.reset import drop_benchmark_database
from mongodb_indexing_lab.indexes.manager import apply_strategy_measured, list_collection_indexes
from mongodb_indexing_lab.scenarios.queries import PreparedQuery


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

        for name, expected_custom_count in (("B", 1), ("L", 4), ("W1", 3), ("W2", 3)):
            application = apply_strategy_measured(collection, name)
            assert len(application.indexes) == expected_custom_count
            assert application.total_size_bytes > 0
            product_id = next(index for index in list_collection_indexes(collection) if index["name"] == "uq_product_id")
            assert product_id["unique"] is True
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
