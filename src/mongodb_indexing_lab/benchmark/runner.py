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
from mongodb_indexing_lab.benchmark.measurement import (
    measure_query_latency,
    measure_write_operation,
)
from mongodb_indexing_lab.benchmark.metrics import (
    IndexObservation,
    MetricRow,
    WriteMetricRow,
    write_index_observation_artifacts,
    write_metric_artifacts,
    write_write_metric_artifacts,
)
from mongodb_indexing_lab.benchmark.profiles import (
    INDEX_SET_NAMES,
    READ_SCENARIO_NAMES,
    deterministic_rotation,
    get_profile,
)
from mongodb_indexing_lab.benchmark.validation import (
    ResultSetSignature,
    calculate_result_set_signature,
)
from mongodb_indexing_lab.config import Settings, serialize_settings
from mongodb_indexing_lab.data.factory import ProductFactory
from mongodb_indexing_lab.data.seed import seed_collection
from mongodb_indexing_lab.db.client import (
    clear_plan_cache,
    collection_stats,
    get_collection,
    get_mongo_client,
    get_server_info,
)
from mongodb_indexing_lab.db.reset import drop_benchmark_database
from mongodb_indexing_lab.indexes.manager import apply_strategy, apply_strategy_measured
from mongodb_indexing_lab.scenarios.queries import ScenarioContext
from mongodb_indexing_lab.scenarios.registry import get_scenario
from mongodb_indexing_lab.visualize import generate_visual_report


MONGO_IMAGE_REFERENCE = (
    "mongo@sha256:49f1d7b87c2ddf918372be5defe7edff8c46703d0b2a56023a3f825e32e1250c"
)
WRITE_OPERATIONS = ("w1_insert", "w2a_stock_update", "w2b_price_update")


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
        "mongo_image_reference": MONGO_IMAGE_REFERENCE,
        "server_parameters": None,
        "python_version": platform.python_version(),
        "package_version": "0.1.0",
        "git_commit_if_available": get_git_commit(),
        "git_dirty_if_available": get_git_dirty_state(),
        "environment": _runtime_environment(settings),
        "config": serialize_settings(settings),
        "scales": profile.scales,
        "scenarios": list(READ_SCENARIO_NAMES),
        "strategies": list(INDEX_SET_NAMES),
        "warmups": profile.warmups,
        "repetitions": profile.repetitions,
        "write_repetitions": profile.write_repetitions,
        "write_batch_size": profile.write_batch_size,
        "rotation": {
            scenario: list(deterministic_rotation(INDEX_SET_NAMES, block))
            for block, scenario in enumerate(READ_SCENARIO_NAMES)
        },
        "artifact_paths": {},
        "seed_summaries": {},
        "warnings": [],
    }
    metrics_rows: list[MetricRow] = []
    write_rows: list[WriteMetricRow] = []
    index_observations: list[IndexObservation] = []
    expected_signatures: dict[tuple[str, str], ResultSetSignature] = {}
    log_lines: list[str] = []
    client = get_mongo_client(settings)
    try:
        server_info = get_server_info(client)
        manifest["mongo_version"] = server_info.get("version")
        manifest["server_parameters"] = _server_parameters(client)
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
            _validate_selectivity(seed_result.tag_counts, seed_result.brand_counts, scale_name)
            context = ScenarioContext(active_product_id=seed_result.selected_active_product_id)
            if reporter is not None:
                reporter.seed_complete(seed_result)

            for block, scenario_name in enumerate(READ_SCENARIO_NAMES):
                scenario = get_scenario(scenario_name)
                for strategy_name in deterministic_rotation(INDEX_SET_NAMES, block):
                    application = apply_strategy_measured(collection, strategy_name)
                    index_observations.extend(
                        IndexObservation(
                            run_id=layout.run_id,
                            profile=profile.name,
                            scale_name=scale_name,
                            document_count=document_count,
                            scenario=scenario_name,
                            strategy=strategy_name,
                            index_name=index.name,
                            keys=index.keys,
                            partial_filter_expression=index.partial_filter_expression,
                            build_time_ms=index.build_time_ms,
                            size_bytes=index.size_bytes,
                            unique=index.unique,
                            set_total_size_bytes=application.total_size_bytes,
                        )
                        for index in application.indexes
                    )
                    prepared_query = scenario.build(context)
                    result_key = (scale_name, scenario_name)
                    signature = calculate_result_set_signature(collection, prepared_query)
                    expected = expected_signatures.setdefault(result_key, signature)
                    if signature != expected:
                        raise RuntimeError(
                            f"Inconsistent result set for {scale_name}/{scenario_name}: "
                            f"{strategy_name} returned {signature.count} documents with SHA-256 "
                            f"{signature.sha256}; expected {expected.count} documents with SHA-256 "
                            f"{expected.sha256}."
                        )
                    if profile.clear_plan_cache_between_strategies:
                        _clear_plan_cache(collection, manifest, log_lines, scenario_name, strategy_name)
                    for warmup in range(profile.warmups):
                        measure_query_latency(collection, prepared_query)
                        if reporter is not None:
                            reporter.warmup_complete(
                                scenario_name=scenario_name,
                                strategy_name=strategy_name,
                                current=warmup + 1,
                                total=profile.warmups,
                            )

                    explain_document = run_explain(collection, prepared_query)
                    raw_explain_path = None
                    if profile.include_raw_explain:
                        raw_explain_file = layout.raw_explain_path(
                            scale_name, scenario_name, strategy_name, 1
                        )
                        write_json(raw_explain_file, explain_document)
                        raw_explain_path = str(raw_explain_file)
                    parsed = parse_explain_metrics(explain_document)
                    if int(parsed["n_returned"]) != signature.count:
                        raise RuntimeError(
                            f"Explain count differs from validated result for "
                            f"{scale_name}/{scenario_name}/{strategy_name}."
                        )
                    for repetition in range(1, profile.repetitions + 1):
                        latency = measure_query_latency(collection, prepared_query)
                        if latency.result_count != signature.count:
                            raise RuntimeError(
                                f"Normal query count differs from validated result for "
                                f"{scale_name}/{scenario_name}/{strategy_name}, repetition "
                                f"{repetition}."
                            )
                        row = MetricRow(
                            run_id=layout.run_id,
                            profile=profile.name,
                            scale_name=scale_name,
                            document_count=document_count,
                            scenario=scenario_name,
                            strategy=strategy_name,
                            repetition=repetition,
                            random_seed=settings.random_seed,
                            execution_time_ms=latency.elapsed_ms,
                            total_docs_examined=int(parsed["total_docs_examined"]),
                            total_keys_examined=int(parsed["total_keys_examined"]),
                            n_returned=latency.result_count,
                            has_sort_stage=bool(parsed["has_sort_stage"]),
                            winning_stage_summary=str(parsed["winning_stage_summary"]),
                            index_name_used=parsed["index_name_used"],
                            raw_explain_path=raw_explain_path,
                            created_at=datetime.now(UTC).isoformat(),
                        )
                        metrics_rows.append(row)
                        if reporter is not None:
                            reporter.measurement_complete(row)

            insert_documents = list(
                ProductFactory(settings.random_seed + 1_000_000).iter_products(
                    profile.write_batch_size
                )
            )
            update_ids = seed_result.write_product_ids[: profile.write_batch_size]
            for block, operation in enumerate(WRITE_OPERATIONS):
                for strategy_name in deterministic_rotation(INDEX_SET_NAMES, block):
                    apply_strategy(collection, strategy_name)
                    for repetition in range(1, profile.write_repetitions + 1):
                        observation = measure_write_operation(
                            collection,
                            operation,
                            documents=insert_documents if operation == "w1_insert" else None,
                            product_ids=update_ids,
                        )
                        if observation.affected_count != profile.write_batch_size:
                            raise RuntimeError(
                                f"Write operation {operation}/{strategy_name} affected "
                                f"{observation.affected_count}; expected {profile.write_batch_size}."
                            )
                        row = WriteMetricRow(
                                run_id=layout.run_id,
                                profile=profile.name,
                                scale_name=scale_name,
                                document_count=document_count,
                                strategy=strategy_name,
                                operation=operation,
                                repetition=repetition,
                                batch_size=profile.write_batch_size,
                                execution_time_ms=observation.elapsed_ms,
                                affected_count=observation.affected_count,
                                created_at=datetime.now(UTC).isoformat(),
                            )
                        write_rows.append(row)
                        if reporter is not None:
                            reporter.write_measurement_complete(row)
            if profile.collect_collection_stats:
                manifest.setdefault("collection_stats", {})[scale_name] = collection_stats(
                    collection
                )

        artifact_paths = write_metric_artifacts(metrics_rows, layout.metrics_dir)
        artifact_paths.update(
            write_index_observation_artifacts(index_observations, layout.metrics_dir)
        )
        artifact_paths.update(write_write_metric_artifacts(write_rows, layout.metrics_dir))
        manifest["artifact_paths"].update(
            {key: str(value) for key, value in artifact_paths.items()}
        )
        manifest["artifact_paths"]["run_root"] = str(layout.root)
        write_manifest(layout, manifest)
        analysis = analyze_run(layout.root, write_artifacts=True)
        manifest["analysis_warnings"] = list(analysis.warnings)
        if profile.generate_charts:
            try:
                visual_paths = generate_visual_report(layout.root)
                manifest["artifact_paths"].update(
                    {key: str(value) for key, value in visual_paths.items()}
                )
                if reporter is not None:
                    reporter.visualization_complete(
                        run_directory=layout.root, paths=visual_paths
                    )
            except RuntimeError as exc:
                manifest["warnings"].append(str(exc))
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
        raw_explain_file = layout.raw_explain_path(
            scale_name, scenario_name, strategy.name, 1
        )
        write_json(raw_explain_file, explain_document)
        parsed = parse_explain_metrics(explain_document)
        write_manifest(
            layout,
            {
                "run_id": layout.run_id,
                "profile": "explain",
                "status": "success",
                "mongo_version": get_server_info(client).get("version"),
                "mongo_image_reference": MONGO_IMAGE_REFERENCE,
                "server_parameters": _server_parameters(client),
                "python_version": platform.python_version(),
                "git_commit_if_available": get_git_commit(),
                "config": serialize_settings(settings),
                "scales": {scale_name: seed_result.document_count},
                "scenarios": [scenario_name],
                "strategies": [strategy_name],
                "artifact_paths": {"raw_explain": str(raw_explain_file)},
                "warnings": [],
            },
        )
        return {
            "run_id": layout.run_id,
            "metrics": parsed,
            "raw_explain_path": raw_explain_file,
        }
    finally:
        client.close()


def _clear_plan_cache(
    collection: Any,
    manifest: dict[str, Any],
    log_lines: list[str],
    scenario_name: str,
    strategy_name: str,
) -> None:
    try:
        clear_plan_cache(collection)
    except Exception as exc:
        warning = (
            f"Plan cache could not be cleared for {scenario_name}/{strategy_name}: {exc}"
        )
        manifest["warnings"].append(warning)
        _log(log_lines, warning)


def _server_parameters(client: Any) -> dict[str, Any]:
    try:
        command_line = client.admin.command({"getCmdLineOpts": 1})
    except Exception as exc:
        return {"capture_error": str(exc)}
    return {
        "argv": command_line.get("argv", []),
        "parsed": command_line.get("parsed", {}),
    }


def _validate_selectivity(
    tag_counts: dict[str, int], brand_counts: dict[str, int], scale_name: str
) -> None:
    common_tag = int(tag_counts.get("outdoor", 0))
    rare_tag = int(tag_counts.get("limited", 0))
    common_brand = int(brand_counts.get("Northstar", 0))
    rare_brand = int(brand_counts.get("Summit", 0))
    if rare_tag <= 0 or common_tag < 2 * rare_tag:
        raise RuntimeError(
            f"Tag selectivity sanity check failed for {scale_name}: "
            f"outdoor={common_tag}, limited={rare_tag}."
        )
    if rare_brand <= 0 or common_brand < 3 * rare_brand:
        raise RuntimeError(
            f"Brand selectivity sanity check failed for {scale_name}: "
            f"Northstar={common_brand}, Summit={rare_brand}."
        )


def _log(log_lines: list[str], message: str) -> None:
    log_lines.append(message)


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
