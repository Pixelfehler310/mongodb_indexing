from __future__ import annotations

import importlib
from pathlib import Path


SCALE_ORDER = {
    "tiny": 0,
    "small": 1,
    "medium": 2,
    "large": 3,
}

SCENARIO_TITLES = {
    "standard_category_filter": "Scenario A: Standard Category Filter",
    "shop_filter_sort": "Scenario B: Shop Filter and Sort",
    "tag_search": "Scenario C: Tag Search",
    "active_product_lookup": "Scenario D: Active Product Lookup",
}


STRATEGY_COLORS = {
    "baseline_none": "#7f7f7f",
    "single_category": "#1f77b4",
    "compound_bad_sort_first": "#ff7f0e",
    "compound_esr": "#2ca02c",
    "multikey_tags": "#9467bd",
    "partial_product_active": "#17becf",
}


def generate_charts(run_directory: Path) -> dict[str, Path]:
    pandas, pyplot = _require_visual_dependencies()
    metrics_path = run_directory / "metrics" / "results.csv"
    if not metrics_path.exists():
        raise RuntimeError(f"Metrics file not found: {metrics_path}")
    dataframe = pandas.read_csv(metrics_path)
    if dataframe.empty:
        raise RuntimeError(f"Metrics file is empty: {metrics_path}")

    charts_dir = run_directory / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    chart_paths = {
        "execution_time_chart": charts_dir / "execution_time_by_scale.png",
        "docs_ratio_chart": charts_dir / "docs_examined_ratio.png",
        "keys_examined_chart": charts_dir / "keys_examined_by_strategy.png",
        "sort_stage_heatmap_chart": charts_dir / "sort_stage_heatmap.png",
        "partial_index_chart": charts_dir / "partial_index_evidence.png",
    }

    summary = (
        dataframe.groupby(["scenario", "strategy", "scale_name", "document_count"], dropna=False)
        .agg(
            execution_time_ms=("execution_time_ms", "median"),
            total_docs_examined=("total_docs_examined", "median"),
            total_keys_examined=("total_keys_examined", "median"),
            n_returned=("n_returned", "median"),
            has_sort_stage=("has_sort_stage", "mean"),
        )
        .reset_index()
    )
    summary["scale_order"] = summary["scale_name"].map(SCALE_ORDER).fillna(999)
    summary = summary.sort_values(["scenario", "scale_order", "strategy", "document_count"])
    summary["docs_examined_per_returned"] = summary["total_docs_examined"] / summary["n_returned"].clip(lower=1)
    summary["execution_time_ms_plot"] = summary["execution_time_ms"].clip(lower=0.1)

    _execution_time_chart(pyplot, summary, chart_paths["execution_time_chart"])
    _docs_ratio_chart(pyplot, summary, chart_paths["docs_ratio_chart"])
    _keys_examined_chart(pyplot, summary, chart_paths["keys_examined_chart"])
    _sort_stage_heatmap(pyplot, summary, chart_paths["sort_stage_heatmap_chart"])
    _partial_index_chart(pyplot, summary, chart_paths["partial_index_chart"])
    return chart_paths


def _execution_time_chart(pyplot, summary, output_path: Path) -> None:
    scenarios = list(summary["scenario"].drop_duplicates())
    figure, axes = pyplot.subplots(len(scenarios), 1, figsize=(10, 4 * max(len(scenarios), 1)), squeeze=False)
    for axis, scenario in zip(axes.flatten(), scenarios):
        scenario_frame = summary[summary["scenario"] == scenario]
        for strategy in scenario_frame["strategy"].drop_duplicates():
            strategy_frame = scenario_frame[scenario_frame["strategy"] == strategy].sort_values("document_count")
            axis.plot(
                strategy_frame["document_count"],
                strategy_frame["execution_time_ms_plot"],
                marker="o",
                label=strategy,
                color=STRATEGY_COLORS.get(strategy),
            )
            for _, row in strategy_frame.iterrows():
                label = _format_milliseconds(row["execution_time_ms"])
                axis.annotate(
                    label,
                    (row["document_count"], row["execution_time_ms_plot"]),
                    textcoords="offset points",
                    xytext=(0, 6),
                    ha="center",
                    fontsize=8,
                    color=STRATEGY_COLORS.get(strategy, "#444444"),
                )
        axis.set_title(f"{SCENARIO_TITLES.get(scenario, scenario)}: Execution Time by Scale")
        axis.set_xlabel("Document count")
        axis.set_ylabel("Median execution time (ms)")
        axis.set_yscale("log")
        _apply_axis_headroom(
            axis,
            scenario_frame["execution_time_ms_plot"].tolist(),
            log_scale=True,
        )
        axis.legend()
        axis.grid(alpha=0.3)
        axis.text(
            0.99,
            0.02,
            "Values below 1 ms are plotted at 0.1 and labeled '<1 ms'.",
            transform=axis.transAxes,
            ha="right",
            va="bottom",
            fontsize=8,
            color="#555555",
        )
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    pyplot.close(figure)


def _docs_ratio_chart(pyplot, summary, output_path: Path) -> None:
    scenarios = list(summary["scenario"].drop_duplicates())
    figure, axes = pyplot.subplots(len(scenarios), 1, figsize=(12, 4 * max(len(scenarios), 1)), squeeze=False)
    for axis, scenario in zip(axes.flatten(), scenarios):
        scenario_frame = summary[summary["scenario"] == scenario]
        _grouped_bar_chart(
            pyplot,
            axis,
            scenario_frame,
            value_column="docs_examined_per_returned",
            title=f"{SCENARIO_TITLES.get(scenario, scenario)}: Documents Examined per Returned Document",
            ylabel="Median docs examined / returned",
            log_scale=scenario == "active_product_lookup",
        )
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    pyplot.close(figure)


def _keys_examined_chart(pyplot, summary, output_path: Path) -> None:
    scenarios = list(summary["scenario"].drop_duplicates())
    figure, axes = pyplot.subplots(len(scenarios), 1, figsize=(10, 4 * max(len(scenarios), 1)), squeeze=False)
    for axis, scenario in zip(axes.flatten(), scenarios):
        scenario_frame = summary[summary["scenario"] == scenario]
        _grouped_bar_chart(
            pyplot,
            axis,
            scenario_frame,
            value_column="total_keys_examined",
            title=f"{SCENARIO_TITLES.get(scenario, scenario)}: Keys Examined by Strategy and Scale",
            ylabel="Median keys examined",
        )
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    pyplot.close(figure)


def _sort_stage_heatmap(pyplot, summary, output_path: Path) -> None:
    scenario_frame = summary[summary["scenario"] == "shop_filter_sort"]
    if scenario_frame.empty:
        raise RuntimeError("No Scenario B rows available for sort-stage heatmap generation.")
    pivot = scenario_frame.pivot(index="strategy", columns="scale_name", values="has_sort_stage").fillna(0.0)
    figure, axis = pyplot.subplots(figsize=(8, 4))
    image = axis.imshow(pivot.values, cmap="YlOrRd", vmin=0.0, vmax=1.0)
    axis.set_xticks(range(len(pivot.columns)))
    axis.set_xticklabels(list(pivot.columns))
    axis.set_yticks(range(len(pivot.index)))
    axis.set_yticklabels(list(pivot.index))
    axis.set_title("Scenario B: Sort Stage Rate")
    for row_index, strategy_name in enumerate(pivot.index):
        for column_index, scale_name in enumerate(pivot.columns):
            value = pivot.loc[strategy_name, scale_name]
            axis.text(column_index, row_index, f"{value:.0%}", ha="center", va="center", color="#1a1a1a")
    figure.colorbar(image, ax=axis, label="Rate")
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    pyplot.close(figure)


def _partial_index_chart(pyplot, summary, output_path: Path) -> None:
    scenario_frame = summary[summary["scenario"] == "active_product_lookup"].sort_values("strategy")
    if scenario_frame.empty:
        raise RuntimeError("No Scenario D rows available for partial-index evidence chart generation.")
    figure, axes = pyplot.subplots(1, 2, figsize=(14, 5))
    _grouped_bar_chart(
        pyplot,
        axes[0],
        scenario_frame,
        value_column="total_docs_examined",
        title="Scenario D: Documents Examined",
        ylabel="Median docs examined",
        log_scale=True,
    )
    _grouped_bar_chart(
        pyplot,
        axes[1],
        scenario_frame,
        value_column="total_keys_examined",
        title="Scenario D: Keys Examined",
        ylabel="Median keys examined",
    )
    figure.suptitle("Partial Index Evidence by Scale")
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    pyplot.close(figure)


def _grouped_bar_chart(
    pyplot,
    axis,
    scenario_frame,
    *,
    value_column: str,
    title: str,
    ylabel: str,
    log_scale: bool = False,
) -> None:
    scales = list(scenario_frame.sort_values("scale_order")["scale_name"].drop_duplicates())
    strategies = list(scenario_frame["strategy"].drop_duplicates())
    positions = list(range(len(scales)))
    width = 0.8 / max(len(strategies), 1)

    for strategy_index, strategy in enumerate(strategies):
        strategy_frame = (
            scenario_frame[scenario_frame["strategy"] == strategy]
            .set_index("scale_name")
            .reindex(scales)
        )
        values = strategy_frame[value_column].tolist()
        offset = (strategy_index - (len(strategies) - 1) / 2) * width
        x_positions = [position + offset for position in positions]
        bars = axis.bar(
            x_positions,
            values,
            width=width,
            label=strategy,
            color=STRATEGY_COLORS.get(strategy, "#444444"),
        )
        y_max = max(float(value) for value in values) if values else 0.0
        text_height = max(y_max * 0.02, 0.2)
        for bar, value in zip(bars, values):
            numeric_value = float(value)
            if value_column == "docs_examined_per_returned":
                label = _format_ratio(numeric_value)
            else:
                label = _format_integer(numeric_value)

            if numeric_value == 0.0:
                axis.text(
                    bar.get_x() + bar.get_width() / 2,
                    text_height,
                    label,
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    color="#555555",
                    rotation=90 if len(scales) > 2 else 0,
                )
                continue

            if log_scale:
                label_y = numeric_value * 1.08
            else:
                label_y = numeric_value + text_height

            axis.text(
                bar.get_x() + bar.get_width() / 2,
                label_y,
                label,
                ha="center",
                va="bottom",
                fontsize=8,
                color="#333333",
                rotation=90 if len(scales) > 2 else 0,
            )

    axis.set_xticks(positions)
    axis.set_xticklabels(scales)
    axis.set_title(title)
    axis.set_ylabel(ylabel)
    axis.set_xlabel("Scale")
    axis.grid(axis="y", alpha=0.3)
    axis.legend()
    if log_scale:
        axis.set_yscale("log")
    values_for_limits = [float(value) for value in scenario_frame[value_column].tolist()]
    _apply_axis_headroom(axis, values_for_limits, log_scale=log_scale)


def _format_milliseconds(value: float) -> str:
    if float(value) < 1.0:
        return "<1 ms"
    if float(value).is_integer():
        return f"{int(value)} ms"
    return f"{value:.1f} ms"


def _format_integer(value: float) -> str:
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.1f}"


def _format_ratio(value: float) -> str:
    if value >= 100:
        return f"{value:,.0f}"
    if value >= 10:
        return f"{value:.1f}"
    return f"{value:.2f}"


def _apply_axis_headroom(axis, values: list[float], *, log_scale: bool) -> None:
    finite_values = [float(value) for value in values if float(value) >= 0.0]
    if not finite_values:
        return

    maximum = max(finite_values)
    if maximum <= 0.0:
        axis.set_ylim(0.0, 1.0)
        return

    if log_scale:
        positive_values = [value for value in finite_values if value > 0.0]
        minimum = min(positive_values) if positive_values else 0.1
        lower = max(minimum / 2.0, 0.1)
        upper = maximum * 3.0
        axis.set_ylim(lower, upper)
        return

    upper = maximum * 1.25 + max(maximum * 0.05, 0.5)
    axis.set_ylim(0.0, upper)


def _require_visual_dependencies():
    try:
        pandas = importlib.import_module("pandas")
        pyplot = importlib.import_module("matplotlib.pyplot")
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "Visualization dependencies are missing. Install them with pip install -e .[visual] "
            "or pip install -e .[all]."
        ) from exc
    return pandas, pyplot
