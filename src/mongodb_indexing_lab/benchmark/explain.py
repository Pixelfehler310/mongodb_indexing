from __future__ import annotations

from typing import Any

from mongodb_indexing_lab.scenarios.queries import PreparedQuery


def run_explain(collection: Any, prepared_query: PreparedQuery) -> dict[str, Any]:
    command: dict[str, Any] = {
        "find": collection.name,
        "filter": prepared_query.filter,
    }
    if prepared_query.sort:
        command["sort"] = dict(prepared_query.sort)
    if prepared_query.limit is not None:
        command["limit"] = prepared_query.limit
    if prepared_query.projection is not None:
        command["projection"] = prepared_query.projection
    return collection.database.command("explain", command, verbosity="executionStats")


def parse_explain_metrics(explain_document: dict[str, Any]) -> dict[str, Any]:
    execution_stats = explain_document.get("executionStats", {})
    query_planner = explain_document.get("queryPlanner", {})
    winning_plan = query_planner.get("winningPlan") or execution_stats.get("executionStages", {})
    execution_stage = execution_stats.get("executionStages", {})
    n_returned = execution_stats.get("nReturned")
    if n_returned is None:
        n_returned = _find_first_matching_value(execution_stage, "nReturned") or 0
    return {
        "execution_time_ms": float(execution_stats.get("executionTimeMillis", 0.0)),
        "total_docs_examined": int(execution_stats.get("totalDocsExamined", 0)),
        "total_keys_examined": int(execution_stats.get("totalKeysExamined", 0)),
        "n_returned": int(n_returned),
        "has_sort_stage": _contains_stage(explain_document, {"SORT", "SORT_KEY_GENERATOR"}),
        "winning_stage_summary": summarize_winning_plan(winning_plan),
        "index_name_used": _find_first_matching_value(explain_document, "indexName"),
    }


def summarize_winning_plan(plan_document: dict[str, Any] | None) -> str:
    if not plan_document:
        return "UNKNOWN"
    stages: list[str] = []
    _collect_stages(plan_document, stages)
    return " > ".join(stages) if stages else "UNKNOWN"


def _collect_stages(node: Any, stages: list[str]) -> None:
    if isinstance(node, dict):
        stage = node.get("stage") or node.get("queryPlan", {}).get("stage")
        if isinstance(stage, str):
            stages.append(stage)
        for child in (
            node.get("inputStage"),
            node.get("outerStage"),
            node.get("innerStage"),
            node.get("thenStage"),
            node.get("elseStage"),
        ):
            if child:
                _collect_stages(child, stages)
        for child in node.get("inputStages", []):
            _collect_stages(child, stages)
        for child in node.get("shards", []):
            _collect_stages(child, stages)
        winning = node.get("winningPlan")
        if winning:
            _collect_stages(winning, stages)
        query_plan = node.get("queryPlan")
        if query_plan:
            _collect_stages(query_plan, stages)
    elif isinstance(node, list):
        for item in node:
            _collect_stages(item, stages)


def _contains_stage(node: Any, stage_names: set[str]) -> bool:
    if isinstance(node, dict):
        stage = node.get("stage") or node.get("queryPlan", {}).get("stage")
        if stage in stage_names:
            return True
        return any(_contains_stage(value, stage_names) for value in node.values())
    if isinstance(node, list):
        return any(_contains_stage(item, stage_names) for item in node)
    return False


def _find_first_matching_value(node: Any, key_name: str) -> Any | None:
    if isinstance(node, dict):
        if key_name in node:
            return node[key_name]
        for value in node.values():
            result = _find_first_matching_value(value, key_name)
            if result is not None:
                return result
    if isinstance(node, list):
        for item in node:
            result = _find_first_matching_value(item, key_name)
            if result is not None:
                return result
    return None
