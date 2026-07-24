from __future__ import annotations

import argparse
from pathlib import Path

from mongodb_indexing_lab.benchmark.runner import run_benchmark, run_single_explain
from mongodb_indexing_lab.config import load_settings
from mongodb_indexing_lab.db.client import get_collection, get_mongo_client, get_server_info
from mongodb_indexing_lab.data.seed import seed_dataset
from mongodb_indexing_lab.indexes.manager import apply_strategy, list_collection_indexes
from mongodb_indexing_lab.indexes.registry import list_strategies
from mongodb_indexing_lab.terminal import (
    RichBenchmarkReporter,
    build_console,
    print_applied_indexes,
    print_connection_status,
    print_error,
    print_explain_result,
    print_seed_result,
    print_strategy_list,
    print_visualize_complete,
)
from mongodb_indexing_lab.visualize import generate_visual_report, resolve_run_directory


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mongodb_indexing_lab",
        description="MongoDB indexing benchmark lab",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    parser.add_argument("--mongo-uri", dest="mongo_uri")
    parser.add_argument("--database-name", dest="database_name")
    parser.add_argument("--collection-name", dest="collection_name")
    parser.add_argument("--artifact-root", dest="artifact_root")
    parser.add_argument("--random-seed", dest="random_seed", type=int)

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("test-connection", help="Verify MongoDB connectivity")

    seed_parser = subparsers.add_parser("seed", help="Seed a benchmark dataset")
    seed_parser.add_argument("--scale", default="tiny")
    seed_parser.add_argument("--reset", action="store_true")

    indexes_parser = subparsers.add_parser("indexes", help="Manage benchmark index strategies")
    indexes_subparsers = indexes_parser.add_subparsers(dest="indexes_command", required=True)
    indexes_subparsers.add_parser("list", help="List available index strategies")
    indexes_apply = indexes_subparsers.add_parser("apply", help="Apply one index strategy")
    indexes_apply.add_argument("--strategy", required=True)

    explain_parser = subparsers.add_parser("explain", help="Run one explain scenario")
    explain_parser.add_argument("--scale", default="tiny")
    explain_parser.add_argument("--scenario", required=True)
    explain_parser.add_argument("--strategy", required=True)

    benchmark_parser = subparsers.add_parser("benchmark", help="Run a benchmark profile")
    benchmark_parser.add_argument("--profile", default=None)

    visualize_parser = subparsers.add_parser("visualize", help="Generate charts from a prior run")
    visualize_target = visualize_parser.add_mutually_exclusive_group(required=True)
    visualize_target.add_argument("--latest", action="store_true")
    visualize_target.add_argument("--run-id")

    return parser


def main(argv: list[str] | None = None) -> int:
    console = build_console()
    parser = build_parser()
    args = parser.parse_args(argv)
    overrides = {
        "mongo_uri": args.mongo_uri,
        "database_name": args.database_name,
        "collection_name": args.collection_name,
        "artifact_root": args.artifact_root,
        "random_seed": args.random_seed,
    }
    settings = load_settings(overrides=overrides)
    try:
        if args.command == "test-connection":
            return _handle_test_connection(settings, console=console)
        if args.command == "seed":
            return _handle_seed(settings, console=console, scale=args.scale, reset=args.reset)
        if args.command == "indexes":
            return _handle_indexes(settings, args, console=console)
        if args.command == "explain":
            return _handle_explain(
                settings,
                console=console,
                scale=args.scale,
                scenario=args.scenario,
                strategy=args.strategy,
            )
        if args.command == "benchmark":
            return _handle_benchmark(settings, console=console, profile=args.profile)
        if args.command == "visualize":
            return _handle_visualize(settings, console=console, latest=args.latest, run_id=args.run_id)
    except Exception as exc:
        print_error(console, str(exc))
        return 1
    parser.error(f"Unsupported command: {args.command}")
    return 2


def _handle_test_connection(settings, *, console) -> int:
    client = get_mongo_client(settings)
    try:
        info = get_server_info(client)
    finally:
        client.close()
    print_connection_status(console, info, settings)
    return 0


def _handle_seed(settings, *, console, scale: str, reset: bool) -> int:
    result = seed_dataset(settings, scale_name=scale, reset_database=reset)
    print_seed_result(console, result)
    return 0


def _handle_indexes(settings, args: argparse.Namespace, *, console) -> int:
    if args.indexes_command == "list":
        print_strategy_list(console, list_strategies())
        return 0
    client = get_mongo_client(settings)
    try:
        collection = get_collection(client, settings)
        strategy = apply_strategy(collection, args.strategy)
        indexes = list_collection_indexes(collection)
    finally:
        client.close()
    print_applied_indexes(console, strategy, indexes)
    return 0


def _handle_explain(settings, *, console, scale: str, scenario: str, strategy: str) -> int:
    result = run_single_explain(
        settings,
        scale_name=scale,
        scenario_name=scenario,
        strategy_name=strategy,
    )
    print_explain_result(console, result)
    return 0


def _handle_benchmark(settings, *, console, profile: str | None) -> int:
    reporter = RichBenchmarkReporter(console)
    run_benchmark(
        settings,
        profile_name=profile or settings.default_profile,
        reporter=reporter,
    )
    return 0


def _handle_visualize(settings, *, console, latest: bool, run_id: str | None) -> int:
    run_directory = resolve_run_directory(
        Path(settings.artifact_root),
        run_id=run_id,
        latest=latest,
    )
    generate_visual_report(run_directory)
    print_visualize_complete(console, run_directory)
    return 0
