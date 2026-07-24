import pytest

from mongodb_indexing_lab.benchmark.explain import parse_explain_metrics, run_explain
from mongodb_indexing_lab.benchmark.validation import calculate_result_set_signature
from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.db.client import get_collection, get_mongo_client
from mongodb_indexing_lab.db.reset import drop_benchmark_database
from mongodb_indexing_lab.indexes.manager import (
    apply_strategy_measured,
    list_collection_indexes,
)
from mongodb_indexing_lab.scenarios.queries import PreparedQuery


@pytest.mark.integration
def test_full_and_partial_product_indexes_are_created_and_measured() -> None:
    settings = Settings(database_name="mongodb_indexing_lab_integration")
    client = get_mongo_client(settings)
    try:
        drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        collection.insert_many(
            [
                {"productId": "active", "isActive": True},
                {"productId": "inactive", "isActive": False},
            ]
        )

        full = apply_strategy_measured(collection, "full_product_id")
        assert full.indexes[0].size_bytes > 0
        assert full.indexes[0].partial_filter_expression is None

        partial = apply_strategy_measured(collection, "partial_product_active")
        assert partial.indexes[0].size_bytes > 0
        index = next(
            item
            for item in list_collection_indexes(collection)
            if item["name"] == "idx_product_id_active_only"
        )
        assert index["partialFilterExpression"] == {"isActive": True}
    finally:
        drop_benchmark_database(client, settings)
        client.close()


@pytest.mark.integration
def test_index_strategies_preserve_results_and_change_plan_structure() -> None:
    settings = Settings(database_name="mongodb_indexing_lab_integration")
    client = get_mongo_client(settings)
    try:
        drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        collection.insert_many(
            [
                {
                    "productId": "active",
                    "isActive": True,
                    "category": "Sports",
                },
                {
                    "productId": "other",
                    "isActive": False,
                    "category": "Books",
                },
            ]
        )
        category_query = PreparedQuery(filter={"category": "Sports"})

        apply_strategy_measured(collection, "baseline_none")
        baseline_signature = calculate_result_set_signature(collection, category_query)
        baseline_plan = parse_explain_metrics(run_explain(collection, category_query))

        apply_strategy_measured(collection, "single_category")
        indexed_signature = calculate_result_set_signature(collection, category_query)
        indexed_plan = parse_explain_metrics(run_explain(collection, category_query))

        assert indexed_signature == baseline_signature
        assert "COLLSCAN" in baseline_plan["winning_stage_summary"]
        assert "IXSCAN" in indexed_plan["winning_stage_summary"]

        lookup = PreparedQuery(filter={"productId": "active", "isActive": True})
        apply_strategy_measured(collection, "full_product_id")
        full_signature = calculate_result_set_signature(collection, lookup)
        apply_strategy_measured(collection, "partial_product_active")
        partial_signature = calculate_result_set_signature(collection, lookup)

        assert full_signature == partial_signature
    finally:
        drop_benchmark_database(client, settings)
        client.close()
