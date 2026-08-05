from __future__ import annotations

from pathlib import Path
from statistics import median
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text

from mongodb_indexing_lab.benchmark.metrics import MetricRow, WriteMetricRow
from mongodb_indexing_lab.benchmark.profiles import (
    INDEX_SET_NAMES,
    READ_SCENARIO_NAMES,
    RunProfile,
)
from mongodb_indexing_lab.config import Settings
from mongodb_indexing_lab.data.seed import SeedResult
from mongodb_indexing_lab.indexes.registry import IndexStrategy


def build_console() -> Console:
    return Console()


def print_error(console: Console, message: str) -> None:
    console.print(Panel(str(message), title="Command Failed", border_style="red"))


def print_connection_status(console: Console, info: dict[str, Any], settings: Settings) -> None:
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column()
    table.add_row("Status", "[bold green]PASS[/]")
    table.add_row("MongoDB", str(info.get("version", "unknown")))
    table.add_row("Database", settings.database_name)
    table.add_row("Collection", settings.collection_name)
    table.add_row("Artifacts", settings.artifact_root)
    console.print(Panel(table, title="MongoDB Connection", border_style="green"))


def print_seed_result(console: Console, result: SeedResult) -> None:
    table = Table(title=f"Seeded {result.scale_name}", show_header=True, header_style="bold cyan")
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_row("Documents", f"{result.document_count:,}")
    table.add_row("Active", f"{result.active_count:,}")
    table.add_row("Inactive", f"{result.inactive_count:,}")
    table.add_section()
    for category, count in result.category_counts.items():
        table.add_row(f"Category: {category}", f"{count:,}")
    table.add_section()
    for tag, count in list(result.tag_counts.items())[:5]:
        table.add_row(f"Top tag: {tag}", f"{count:,}")
    console.print(table)


def print_strategy_list(console: Console, strategies: list[IndexStrategy]) -> None:
    table = Table(title="Index Strategies", show_header=True, header_style="bold cyan")
    table.add_column("Strategy", style="bold")
    table.add_column("Description")
    table.add_column("Creates")
    for strategy in strategies:
        creates = ", ".join(index.name for index in strategy.indexes_to_create) or "custom indexes: none"
        table.add_row(strategy.name, strategy.description, creates)
    console.print(table)


def print_applied_indexes(console: Console, strategy: IndexStrategy, indexes: list[dict[str, Any]]) -> None:
    table = Table(title=f"Applied Strategy: {strategy.name}", show_header=True, header_style="bold cyan")
    table.add_column("Index")
    table.add_column("Keys")
    table.add_column("Partial Filter")
    for index in indexes:
        table.add_row(
            str(index.get("name", "unknown")),
            str(index.get("key", {})),
            str(index.get("partialFilterExpression", "")),
        )
    console.print(table)


def print_explain_result(console: Console, result: dict[str, Any]) -> None:
    metrics = result["metrics"]
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column()
    table.add_row("Run id", str(result["run_id"]))
    table.add_row("Winning plan", str(metrics["winning_stage_summary"]))
    table.add_row("Execution time", f"{metrics['execution_time_ms']} ms")
    table.add_row("Docs examined", f"{metrics['total_docs_examined']:,}")
    table.add_row("Keys examined", f"{metrics['total_keys_examined']:,}")
    table.add_row("Returned", f"{metrics['n_returned']:,}")
    table.add_row("Sort stage", _yes_no(metrics["has_sort_stage"]))
    table.add_row("Raw explain", str(result["raw_explain_path"]))
    console.print(Panel(table, title="Explain Result", border_style="cyan"))


def print_visualize_complete(console: Console, run_directory: Path) -> None:
    table = Table.grid(padding=(0, 2))
    table.add_column(style="bold cyan")
    table.add_column()
    table.add_row("Run", str(run_directory))
    table.add_row("Dashboard", str(run_directory / "report" / "dashboard.html"))
    table.add_row("Summary", str(run_directory / "report" / "summary.md"))
    table.add_row("Charts", str(run_directory / "charts"))
    console.print(Panel(table, title="Visual Artifacts Regenerated", border_style="green"))


class RichBenchmarkReporter:
    def __init__(self, console: Console | None = None) -> None:
        self.console = console or build_console()
        self._progress: Progress | None = None
        self._task_id: int | None = None
        self._rows: list[MetricRow] = []

    def start_run(
        self,
        *,
        run_id: str,
        profile: RunProfile,
        settings: Settings,
        server_info: dict[str, Any],
    ) -> None:
        table = Table.grid(padding=(0, 2))
        table.add_column(style="bold cyan", no_wrap=True)
        table.add_column()
        table.add_row("Run", run_id)
        table.add_row("Profile", profile.name)
        table.add_row("MongoDB", str(server_info.get("version", "unknown")))
        table.add_row("Database", settings.database_name)
        table.add_row("Seed", str(settings.random_seed))
        table.add_row("Scales", ", ".join(f"{name}={count:,}" for name, count in profile.scales.items()))
        self.console.print(Panel(table, title="MongoDB Indexing Benchmark", border_style="cyan"))
        self._progress = Progress(
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=self.console,
        )
        self._progress.start()
        self._task_id = self._progress.add_task("Preparing benchmark", total=_total_steps(profile))

    def start_scale(self, *, scale_name: str, document_count: int) -> None:
        self.console.rule(f"Scale: {scale_name} ({document_count:,} documents)")
        self._update_description(f"Seeding {scale_name}")

    def seed_complete(self, result: SeedResult) -> None:
        self._advance(f"Seeded {result.scale_name}")
        seed_line = Text.assemble(
            ("Seeded ", "bold"),
            (f"{result.document_count:,}", "green"),
            " documents; ",
            (f"{result.active_count:,}", "green"),
            " active, ",
            (f"{result.inactive_count:,}", "yellow"),
            " inactive.",
        )
        self.console.print(seed_line)

    def warmup_complete(
        self,
        *,
        scenario_name: str,
        strategy_name: str,
        current: int,
        total: int,
    ) -> None:
        self._advance(f"Warmup {current}/{total}: {scenario_name} / {strategy_name}")

    def measurement_complete(self, row: MetricRow) -> None:
        self._rows.append(row)
        self._advance(f"Measured {row.scenario} / {row.strategy}")
        sort_text = "[red]yes[/]" if row.has_sort_stage else "[green]no[/]"
        self.console.print(
            "[bold]{scenario}[/] [dim]/[/] [cyan]{strategy}[/] "
            "rep [yellow]{rep}[/]: time [green]{time} ms[/], docs [magenta]{docs}[/], "
            "keys [blue]{keys}[/], returned [white]{returned}[/], sort {sort}".format(
                scenario=row.scenario,
                strategy=row.strategy,
                rep=row.repetition,
                time=row.execution_time_ms,
                docs=f"{row.total_docs_examined:,}",
                keys=f"{row.total_keys_examined:,}",
                returned=f"{row.n_returned:,}",
                sort=sort_text,
            )
        )

    def write_measurement_complete(self, row: WriteMetricRow) -> None:
        self._advance(f"Measured {row.operation} / {row.strategy}")

    def visualization_complete(self, *, run_directory: Path, paths: dict[str, Path]) -> None:
        self._advance("Generated visual report")
        table = Table(title="Generated Artifacts", show_header=True, header_style="bold cyan")
        table.add_column("Artifact")
        table.add_column("Path")
        table.add_row("Run root", str(run_directory))
        for name, path in sorted(paths.items()):
            table.add_row(name, str(path))
        self.console.print(table)

    def visualization_warning(self, message: str) -> None:
        self.console.print(Panel(message, title="Visualization Warning", border_style="yellow"))

    def finish(self, *, run_directory: Path, row_count: int, warnings: list[str]) -> None:
        self._stop_progress()
        self._print_scenario_summaries()
        table = Table.grid(padding=(0, 2))
        table.add_column(style="bold cyan")
        table.add_column()
        table.add_row("Status", "[bold green]success[/]")
        table.add_row("Rows", f"{row_count:,}")
        table.add_row("Run directory", str(run_directory))
        table.add_row("Dashboard", str(run_directory / "report" / "dashboard.html"))
        table.add_row("Warnings", str(len(warnings)))
        self.console.print(Panel(table, title="Benchmark Complete", border_style="green"))

    def fail(self, message: str) -> None:
        self._stop_progress()
        print_error(self.console, message)

    def _advance(self, description: str) -> None:
        if self._progress is None or self._task_id is None:
            return
        self._progress.update(self._task_id, description=description)
        self._progress.advance(self._task_id)

    def _update_description(self, description: str) -> None:
        if self._progress is not None and self._task_id is not None:
            self._progress.update(self._task_id, description=description)

    def _stop_progress(self) -> None:
        if self._progress is not None:
            self._progress.stop()
            self._progress = None
            self._task_id = None

    def _print_scenario_summaries(self) -> None:
        if not self._rows:
            return
        self.console.print(
            Panel(
                "Median values across measured repetitions.",
                title="Scenario Summaries",
                border_style="cyan",
            )
        )
        grouped = _group_rows_by_scenario_scale_strategy(self._rows)
        scenario_names = sorted({key[0] for key in grouped})
        for scenario_name in scenario_names:
            table = Table(title=f"Scenario: {scenario_name}", show_header=True, header_style="bold cyan")
            table.add_column("Scale", no_wrap=True)
            table.add_column("Strategy", style="cyan", no_wrap=True)
            table.add_column("Median ms", justify="right")
            table.add_column("Docs", justify="right")
            table.add_column("Keys", justify="right")
            table.add_column("Returned", justify="right")
            table.add_column("Sort", justify="center")
            for key in sorted(grouped):
                current_scenario, scale_name, strategy_name = key
                if current_scenario != scenario_name:
                    continue
                rows = grouped[key]
                sort_rate = sum(1 for row in rows if row.has_sort_stage) / len(rows)
                table.add_row(
                    scale_name,
                    strategy_name,
                    _format_number(_median([row.execution_time_ms for row in rows]), digits=2),
                    _format_number(_median([row.total_docs_examined for row in rows]), digits=0),
                    _format_number(_median([row.total_keys_examined for row in rows]), digits=0),
                    _format_number(_median([row.n_returned for row in rows]), digits=0),
                    _format_sort_rate(sort_rate),
                )
            self.console.print(table)


def _total_steps(profile: RunProfile) -> int:
    scenario_strategy_count = len(READ_SCENARIO_NAMES) * len(INDEX_SET_NAMES)
    write_steps = 3 * len(INDEX_SET_NAMES) * profile.write_repetitions
    per_scale_steps = (
        1
        + (scenario_strategy_count * (profile.warmups + profile.repetitions))
        + write_steps
    )
    chart_steps = 1 if profile.generate_charts else 0
    return max(1, (per_scale_steps * len(profile.scales)) + chart_steps)


def _yes_no(value: bool) -> str:
    return "[red]yes[/]" if value else "[green]no[/]"


def _median(values: list[float | int]) -> float:
    if not values:
        return 0.0
    return float(median(values))


def _group_rows_by_scenario_scale_strategy(
    rows: list[MetricRow],
) -> dict[tuple[str, str, str], list[MetricRow]]:
    grouped: dict[tuple[str, str, str], list[MetricRow]] = {}
    for row in rows:
        key = (row.scenario, row.scale_name, row.strategy)
        grouped.setdefault(key, []).append(row)
    return grouped


def _format_number(value: float, *, digits: int) -> str:
    if digits == 0:
        return f"{int(round(value)):,}"
    return f"{value:,.{digits}f}"


def _format_sort_rate(value: float) -> str:
    if value == 0:
        return "[green]0%[/]"
    if value == 1:
        return "[red]100%[/]"
    return f"[yellow]{value:.0%}[/]"
