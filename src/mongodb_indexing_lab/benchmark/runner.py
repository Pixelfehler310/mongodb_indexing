from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import platform
from typing import Any

from mongodb_indexing_lab.benchmark.artifacts import (
    create_artifact_layout,
    get_git_commit,
    write_json,
    write_manifest,
)
from mongodb_indexing_lab.benchmark.explain import parse_explain_metrics, run_explain
from mongodb_indexing_lab.benchmark.metrics import MetricRow, write_metric_artifacts
from mongodb_indexing_lab.benchmark.profiles import SCENARIO_STRATEGY_MATRIX, get_profile
from mongodb_indexing_lab.config import Settings, serialize_settings
from mongodb_indexing_lab.data.seed import seed_collection
from mongodb_indexing_lab.db.client import clear_plan_cache, collection_stats, get_collection, get_mongo_client, get_server_info
from mongodb_indexing_lab.db.reset import drop_benchmark_database
from mongodb_indexing_lab.indexes.manager import apply_strategy
from mongodb_indexing_lab.scenarios.registry import get_scenario
from mongodb_indexing_lab.visualize import generate_visual_report


def run_benchmark(settings: Settings, *, profile_name: str) -> Path:
    profile = get_profile(profile_name)
    layout = create_artifact_layout(settings.artifact_root_path, profile.name)
    started_at = datetime.now(UTC)
    manifest: dict[str, Any] = {
        "run_id": layout.run_id,
        "profile": profile.name,
        "started_at": started_at.isoformat(),
        "finished_at": None,
        "status": "running",
        "mongo_version": None,
        "python_version": platform.python_version(),
        "package_version": "0.1.0",
        "git_commit_if_available": get_git_commit(),
        "config": serialize_settings(settings),
        "scales": profile.scales,
        "scenarios": list(SCENARIO_STRATEGY_MATRIX.keys()),
        "strategies": SCENARIO_STRATEGY_MATRIX,
        "warmups": profile.warmups,
        "repetitions": profile.repetitions,
        "artifact_paths": {},
        "seed_summaries": {},
        "warnings": [],
    }
    metrics_rows: list[MetricRow] = []
    log_lines: list[str] = []
    client = get_mongo_client(settings)
    try:
        server_info = get_server_info(client)
        manifest["mongo_version"] = server_info.get("version")
        for scale_name, document_count in profile.scales.items():
            _log(log_lines, f"Scale: {scale_name} ({document_count} documents)")
            if profile.reset_database:
                drop_benchmark_database(client, settings)
            collection = get_collection(client, settings)
            seed_result = seed_collection(
                collection,
                settings,
                scale_name=scale_name,
                document_count=document_count,
            )
            manifest["seed_summaries"][scale_name] = seed_result.to_dict()
            for scenario_name, strategy_names in SCENARIO_STRATEGY_MATRIX.items():
                scenario = get_scenario(scenario_name)
                for strategy_name in strategy_names:
                    strategy = apply_strategy(collection, strategy_name)
                    if profile.clear_plan_cache_between_strategies:
                        clear_plan_cache(collection)
                    for warmup in range(profile.warmups):
                        prepared_query = scenario.build(collection)
                        run_explain(collection, prepared_query)
                        _log(
                            log_lines,
                            f"Warmup {warmup + 1}/{profile.warmups}: {scenario_name} with {strategy.name}",
                        )
                    for repetition in range(1, profile.repetitions + 1):
                        prepared_query = scenario.build(collection)
                        explain_document = run_explain(collection, prepared_query)
                        raw_explain_path = None
                        if profile.include_raw_explain:
                            raw_explain_file = layout.raw_explain_path(
                                scale_name,
                                scenario_name,
                                strategy.name,
                                repetition,
                            )
                            write_json(raw_explain_file, explain_document)
                            raw_explain_path = str(raw_explain_file)
                        parsed = parse_explain_metrics(explain_document)
                        row = MetricRow(
                            run_id=layout.run_id,
                            profile=profile.name,
                            scale_name=scale_name,
                            document_count=document_count,
                            scenario=scenario_name,
                            strategy=strategy.name,
                            repetition=repetition,
                            random_seed=settings.random_seed,
                            execution_time_ms=parsed["execution_time_ms"],
                            total_docs_examined=parsed["total_docs_examined"],
                            total_keys_examined=parsed["total_keys_examined"],
                            n_returned=parsed["n_returned"],
                            has_sort_stage=parsed["has_sort_stage"],
                            winning_stage_summary=parsed["winning_stage_summary"],
                            index_name_used=parsed["index_name_used"],
                            raw_explain_path=raw_explain_path,
                            created_at=datetime.now(UTC).isoformat(),
                        )
                        metrics_rows.append(row)
                        _log(
                            log_lines,
                            (
                                f"Scenario={scenario_name} Strategy={strategy.name} Rep={repetition}/{profile.repetitions} "
                                f"Docs={row.total_docs_examined} Keys={row.total_keys_examined} "
                                f"Returned={row.n_returned} Sort={row.has_sort_stage}"
                            ),
                        )
            if profile.collect_collection_stats:
                manifest.setdefault("collection_stats", {})[scale_name] = collection_stats(collection)

        artifact_paths = write_metric_artifacts(metrics_rows, layout.metrics_dir)
        manifest["artifact_paths"].update({key: str(value) for key, value in artifact_paths.items()})
        manifest["artifact_paths"]["run_root"] = str(layout.root)
        write_manifest(layout, manifest)
        if profile.generate_charts:
            try:
                visual_paths = generate_visual_report(layout.root)
                manifest["artifact_paths"].update({key: str(value) for key, value in visual_paths.items()})
            except RuntimeError as exc:
                manifest["warnings"].append(str(exc))
                _log(log_lines, f"Visualization skipped: {exc}")
        manifest["status"] = "success"
        return layout.root
    except Exception as exc:
        manifest["status"] = "failed"
        manifest["error"] = str(exc)
        raise
    finally:
        client.close()
        manifest["finished_at"] = datetime.now(UTC).isoformat()
        (layout.logs_dir / "run.log").write_text("\n".join(log_lines), encoding="utf-8")
        manifest["artifact_paths"]["run_log"] = str(layout.logs_dir / "run.log")
        write_manifest(layout, manifest)


def run_single_explain(
    settings: Settings,
    *,
    scale_name: str,
    scenario_name: str,
    strategy_name: str,
) -> dict[str, Any]:
    profile = get_profile("smoke")
    layout = create_artifact_layout(settings.artifact_root_path, "explain")
    client = get_mongo_client(settings)
    try:
        drop_benchmark_database(client, settings)
        collection = get_collection(client, settings)
        seed_collection(collection, settings, scale_name=scale_name)
        scenario = get_scenario(scenario_name)
        strategy = apply_strategy(collection, strategy_name)
        clear_plan_cache(collection)
        prepared_query = scenario.build(collection)
        explain_document = run_explain(collection, prepared_query)
        raw_explain_file = layout.raw_explain_path(scale_name, scenario_name, strategy.name, 1)
        write_json(raw_explain_file, explain_document)
        parsed = parse_explain_metrics(explain_document)
        manifest = {
            "run_id": layout.run_id,
            "profile": profile.name,
            "started_at": datetime.now(UTC).isoformat(),
            "finished_at": datetime.now(UTC).isoformat(),
            "status": "success",
            "mongo_version": get_server_info(client).get("version"),
            "python_version": platform.python_version(),
            "package_version": "0.1.0",
            "git_commit_if_available": get_git_commit(),
            "config": serialize_settings(settings),
            "scales": {scale_name: layout.run_id},
            "scenarios": [scenario_name],
            "strategies": [strategy_name],
            "warmups": 0,
            "repetitions": 1,
            "artifact_paths": {
                "raw_explain": str(raw_explain_file),
            },
            "warnings": [],
        }
        write_manifest(layout, manifest)
        return {
            "run_id": layout.run_id,
            "metrics": parsed,
            "raw_explain_path": raw_explain_file,
        }
    finally:
        client.close()


def _log(log_lines: list[str], message: str) -> None:
    print(message)
    log_lines.append(message)
