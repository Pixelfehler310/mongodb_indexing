import json
from pathlib import Path

from mongodb_indexing_lab.benchmark.explain import parse_explain_metrics


def _load_fixture(name: str) -> dict:
    fixture_path = Path("tests/fixtures/explain") / name
    return json.loads(fixture_path.read_text(encoding="utf-8"))


def test_explain_parser_extracts_execution_stats_from_fixture() -> None:
    metrics = parse_explain_metrics(_load_fixture("compound_esr_no_sort.json"))

    assert metrics["execution_time_ms"] == 4.0
    assert metrics["total_docs_examined"] == 12
    assert metrics["total_keys_examined"] == 12
    assert metrics["n_returned"] == 12
    assert metrics["has_sort_stage"] is False
    assert metrics["index_name_used"] == "idx_category_active_price_desc"


def test_sort_stage_detector_finds_nested_sort_stage() -> None:
    metrics = parse_explain_metrics(_load_fixture("compound_bad_with_sort.json"))

    assert metrics["has_sort_stage"] is True
    assert "SORT" in metrics["winning_stage_summary"]
