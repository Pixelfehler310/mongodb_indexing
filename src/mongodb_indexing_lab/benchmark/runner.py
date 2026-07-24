from __future__ import annotations

from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import platform
from typing import Any

from mongodb_indexing_lab.benchmark.analysis import analyze_run
from mongodb_indexing_lab.benchmark.artifacts import (
    create_artifact_layout,
    get_git_commit,
    get_git_dirty_state,
    mark_run_successful,
    write_json,
    write_manifest,
)
from mongodb_indexing_lab.benchmark.explain import parse_explain_metrics, run_explain
from mongodb_indexing_lab.benchmark.metrics import (
    IndexObservation,
    MetricRow,
    write_index_observation_artifacts,
    write_metric_artifacts,
)
from mongodb_indexing_lab.benchmark.profiles import SCENARIO_STRATEGY_MATRIX, get_profile
from mongodb_indexing_lab.benchmark.validation import (
    ResultSetSignature,
    calculate_result_set_signature,
)
from mongodb_indexing_lab.config import Settings, serialize_settings
from mongodb_indexing_lab.data.seed import seed_collection
from mongodb_indexing_lab.db.client import clear_plan_cache, collection_stats, get_collection, get_mongo_client, get_server_info
from mongodb_indexing_lab.db.reset import drop_benchmark_database
from mongodb_indexing_lab.indexes.manager import apply_strategy, apply_strategy_measured
from mongodb_indexing_lab.scenarios.queries import ScenarioContext
from mongodb_indexing_lab.scenarios.registry import get_scenario
from mongodb_indexing_lab.visualize import generate_visual_report


def run_benchmark(settings: Settings, *, profile_name: str, reporter: Any | None = None) -> Path:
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
        "git_dirty_if_available": get_git_dirty_state(),
        "environment": _runtime_environment(settings),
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
    index_observations: list[IndexObservation] = []
    expected_result_counts: dict[tuple[str, str], int] = {}
    expected_result_signatures: dict[tuple[str, str], ResultSetSignature] = {}
    log_lines: list[str] = []
    client = get_mongo_client(settings)
    try:
        server_info = get_server_info(client)
        manifest["mongo_version"] = server_info.get("version")
        if reporter is not None:
            reporter.start_run(
                run_id=layout.run_id,
                profile=profile,
                settings=settings,
                server_info=server_info,
            )
        for scale_name, document_count in profile.scales.items():
            _log(log_lines, f"Scale: {scale_name} ({document_count} documents)")
            if reporter is not None:
                reporter.start_scale(scale_name=scale_name, document_count=document_count)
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
            _validate_tag_selectivity(seed_result.tag_counts, scale_name)
            scenario_context = ScenarioContext(
                active_product_id=seed_result.selected_active_product_id
            )
            if reporter is not None:
                reporter.seed_complete(seed_result)
            for scenario_name, strategy_names in SCENARIO_STRATEGY_MATRIX.items():
                scenario = get_scenario(scenario_name)
                for strategy_name in strategy_names:
                    application = apply_strategy_measured(collection, strategy_name)
                    strategy = application.strategy
                    index_observations.extend(
                        IndexObservation(
                            run_id=layout.run_id,
                            profile=profile.name,
                            scale_name=scale_name,
                            document_count=document_count,
                            scenario=scenario_name,
                            strategy=strategy.name,
                            index_name=index.name,
                            keys=index.keys,
                            partial_filter_expression=index.partial_filter_expression,
                            build_time_ms=index.build_time_ms,
                            size_bytes=index.size_bytes,
                        )
                        for index in application.indexes
                    )
                    prepared_query = scenario.build(scenario_context)
                    result_signature = calculate_result_set_signature(
                        collection,
                        prepared_query,
                    )
                    result_key = (scale_name, scenario_name)
                    expected_signature = expected_result_signatures.setdefault(
                        result_key,
                        result_signature,
                    )
                    if result_signature != expected_signature:
                        raise RuntimeError(
                            f"Inconsistent result set for {scale_name}/{scenario_name}: "
                            f"{strategy.name} returned {result_signature.count} documents "
                            f"with SHA-256 {result_signature.sha256}; expected "
                            f"{expected_signature.count} documents with SHA-256 "
                            f"{expected_signature.sha256}."
                        )
                    if profile.clear_plan_cache_between_strategies:
                        try:
                            clear_plan_cache(collection)
                        except Exception as exc:
                            warning = (
                                f"Plan cache could not be cleared for {scenario_name}/"
                                f"{strategy.name}: {exc}"
                            )
                            manifest["warnings"].append(warning)
                            _log(log_lines, warning)
                    for warmup in range(profile.warmups):
                        prepared_query = scenario.build(scenario_context)
                        run_explain(collection, prepared_query)
                        _log(
                            log_lines,
                            f"Warmup {warmup + 1}/{profile.warmups}: {scenario_name} with {strategy.name}",
                        )
                        if reporter is not None:
                            reporter.warmup_complete(
                                scenario_name=scenario_name,
                                strategy_name=strategy.name,
                                current=warmup + 1,
                                total=profile.warmups,
                            )
                    for repetition in range(1, profile.repetitions + 1):
                        prepared_query = scenario.build(scenario_context)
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
                        expected_count = expected_result_counts.setdefault(
                            result_key,
                            row.n_returned,
                        )
                        if row.n_returned != expected_count:
                            raise RuntimeError(
                                f"Inconsistent result count for {scale_name}/{scenario_name}: "
                                f"{strategy.name} repetition {repetition} returned "
                                f"{row.n_returned}; expected {expected_count}."
                            )
                        _log(
                            log_lines,
                            (
                                f"Scenario={scenario_name} Strategy={strategy.name} Rep={repetition}/{profile.repetitions} "
                                f"Docs={row.total_docs_examined} Keys={row.total_keys_examined} "
                                f"Returned={row.n_returned} Sort={row.has_sort_stage}"
                            ),
                        )
                        if reporter is not None:
                            reporter.measurement_complete(row)
            if profile.collect_collection_stats:
                manifest.setdefault("collection_stats", {})[scale_name] = collection_stats(collection)

        artifact_paths = write_metric_artifacts(metrics_rows, layout.metrics_dir)
        artifact_paths.update(
            write_index_observation_artifacts(index_observations, layout.metrics_dir)
        )
        manifest["artifact_paths"].update({key: str(value) for key, value in artifact_paths.items()})
        manifest["artifact_paths"]["run_root"] = str(layout.root)
        write_manifest(layout, manifest)
        analysis = analyze_run(layout.root, write_artifacts=True)
        analysis_paths = {
            "hypothesis_assessment_json": layout.root
            / "analysis"
            / "hypothesis_assessment.json",
            "hypothesis_assessment_csv": layout.root
            / "analysis"
            / "hypothesis_assessment.csv",
        }
        manifest["artifact_paths"].update(
            {key: str(value) for key, value in analysis_paths.items()}
        )
        manifest["analysis_warnings"] = list(analysis.warnings)
        if profile.generate_charts:
            try:
                visual_paths = generate_visual_report(layout.root)
                manifest["artifact_paths"].update({key: str(value) for key, value in visual_paths.items()})
                if reporter is not None:
                    reporter.visualization_complete(run_directory=layout.root, paths=visual_paths)
            except RuntimeError as exc:
                manifest["warnings"].append(str(exc))
                _log(log_lines, f"Visualization skipped: {exc}")
                if reporter is not None:
                    reporter.visualization_warning(str(exc))
        manifest["status"] = "success"
        if reporter is not None:
            reporter.finish(
                run_directory=layout.root,
                row_count=len(metrics_rows),
                warnings=manifest["warnings"],
            )
        return layout.root
    except Exception as exc:
        manifest["status"] = "failed"
        manifest["error"] = str(exc)
        if reporter is not None:
            reporter.fail(str(exc))
        raise
    finally:
        client.close()
        manifest["finished_at"] = datetime.now(UTC).isoformat()
        (layout.logs_dir / "run.log").write_text("\n".join(log_lines), encoding="utf-8")
        manifest["artifact_paths"]["run_log"] = str(layout.logs_dir / "run.log")
        write_manifest(layout, manifest)
        if manifest["status"] == "success":
            mark_run_successful(layout)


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
        seed_result = seed_collection(collection, settings, scale_name=scale_name)
        scenario = get_scenario(scenario_name)
        strategy = apply_strategy(collection, strategy_name)
        clear_plan_cache(collection)
        prepared_query = scenario.build(
            ScenarioContext(active_product_id=seed_result.selected_active_product_id)
        )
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
            "scales": {scale_name: seed_result.document_count},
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
    log_lines.append(message)


def _validate_tag_selectivity(tag_counts: dict[str, int], scale_name: str) -> None:
    common = int(tag_counts.get("outdoor", 0))
    selective = int(tag_counts.get("limited", 0))
    if selective <= 0 or common < 2 * selective:
        raise RuntimeError(
            f"Tag selectivity sanity check failed for {scale_name}: "
            f"outdoor={common}, limited={selective}; expected outdoor >= 2 * limited."
        )


def _runtime_environment(settings: Settings) -> dict[str, Any]:
    packages: dict[str, str | None] = {}
    for package_name in ("pymongo", "pandas", "matplotlib", "plotly", "rich"):
        try:
            packages[package_name] = version(package_name)
        except PackageNotFoundError:
            packages[package_name] = None
    return {
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpu_count": os.cpu_count(),
        "packages": packages,
        "declared_docker_limits": {
            "cpus": settings.docker_cpu_limit,
            "memory_mb": settings.docker_memory_limit_mb,
        },
    }
