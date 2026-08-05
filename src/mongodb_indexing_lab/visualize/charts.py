from __future__ import annotations

import importlib
import os
from pathlib import Path
import tempfile
from typing import Any

from mongodb_indexing_lab.benchmark.analysis import AnalysisResult, analyze_run


SCALE_ORDER = {"tiny": 0, "small": 1, "medium": 2, "large": 3}
SCENARIO_ORDER = {
    "q1_narrow": 0,
    "q1_broad": 1,
    "q2_common": 2,
    "q2_rare": 3,
    "q3_common": 4,
    "q3_rare": 5,
    "q4_product_lookup": 6,
    "standard_category_filter": 0,
    "shop_filter_sort": 1,
    "tag_search": 2,
    "tag_search_selective": 3,
    "active_product_lookup": 4,
}
SCENARIO_TITLES = {
    "q1_narrow": "Q1-eng: Preisbereich",
    "q1_broad": "Q1-breit: Preisbereich",
    "q2_common": "Q2-häufig: outdoor",
    "q2_rare": "Q2-selten: limited",
    "q3_common": "Q3-häufig: Northstar",
    "q3_rare": "Q3-selten: Summit",
    "q4_product_lookup": "Q4: Produkt-ID",
    "standard_category_filter": "A: Kategoriefilter",
    "shop_filter_sort": "B: Shopfilter und Sortierung",
    "tag_search": "C1: Häufiges Tag „outdoor“",
    "tag_search_selective": "C2: Selektiveres Tag „limited“",
    "active_product_lookup": "D: Aktives Produkt per ID",
}
STRATEGY_LABELS = {
    "B": "B (Basis)",
    "L": "L (query-lokal)",
    "W1": "W1 (Wiederverwendung)",
    "W2": "W2 (schlank/partial)",
    "baseline_none": "Baseline (kein Index)",
    "single_category": "Single Field",
    "compound_bad_sort_first": "Compound (Sort zuerst)",
    "compound_esr": "Compound (ESR)",
    "multikey_tags": "Multikey",
    "full_product_id": "Vollständiger Index",
    "partial_product_active": "Partial Index",
}
STRATEGY_COLORS = {
    "B": "#6B7280",
    "L": "#0072B2",
    "W1": "#009E73",
    "W2": "#D55E00",
    "baseline_none": "#6B7280",
    "single_category": "#0072B2",
    "compound_bad_sort_first": "#D55E00",
    "compound_esr": "#009E73",
    "multikey_tags": "#8E5BB7",
    "full_product_id": "#56B4E9",
    "partial_product_active": "#009E73",
}


def generate_charts(
    run_directory: Path,
    analysis: AnalysisResult | None = None,
) -> dict[str, Path]:
    pandas, pyplot = _require_visual_dependencies()
    analysis = analysis or analyze_run(run_directory)
    frame = pandas.DataFrame(analysis.summary_rows)
    if frame.empty:
        raise RuntimeError("Keine aggregierten Metriken für die Visualisierung vorhanden.")
    frame["scale_order"] = frame["scale_name"].map(SCALE_ORDER).fillna(999)
    frame["scenario_order"] = frame["scenario"].map(SCENARIO_ORDER).fillna(999)
    frame = frame.sort_values(["scenario_order", "scale_order", "strategy"])

    charts_dir = run_directory / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}
    figures = {
        "laufzeit_uebersicht": _execution_overview(pyplot, frame),
        "single_field_effizienz": _single_field_figure(pyplot, frame),
        "esr_vergleich": _esr_figure(pyplot, frame),
        "multikey_selektivitaet": _multikey_figure(
            pyplot,
            frame,
            _observed_tag_prevalence(analysis),
        ),
        "partial_index_vergleich": _partial_figure(
            pyplot,
            pandas,
            frame,
            analysis,
        ),
    }
    for name, figure in figures.items():
        png_path = charts_dir / f"{name}.png"
        svg_path = charts_dir / f"{name}.svg"
        figure.savefig(png_path, dpi=300, bbox_inches="tight", facecolor="white")
        figure.savefig(svg_path, bbox_inches="tight", facecolor="white")
        pyplot.close(figure)
        outputs[f"{name}_png"] = png_path
        outputs[f"{name}_svg"] = svg_path
    return outputs


def _execution_overview(pyplot, frame):
    scenarios = list(frame["scenario"].drop_duplicates())
    figure, axes = pyplot.subplots(2, 4, figsize=(17, 8), squeeze=False)
    for axis, scenario in zip(axes.flatten(), scenarios):
        scenario_frame = frame[frame["scenario"] == scenario]
        _line_chart(
            axis,
            scenario_frame,
            "median_execution_time_ms",
            "Median der Ausführungszeit (ms)",
            error_columns=("q1_execution_time_ms", "q3_execution_time_ms"),
        )
        axis.set_title(SCENARIO_TITLES.get(scenario, scenario))
    for axis in axes.flatten()[len(scenarios):]:
        axis.axis("off")
    figure.suptitle(
        "Ausführungszeit nach Datenmenge und Indexstrategie",
        fontsize=16,
        fontweight="bold",
    )
    figure.tight_layout()
    return figure


def _single_field_figure(pyplot, frame):
    scenario_frame = frame[frame["scenario"] == "q1_narrow"]
    figure, axes = pyplot.subplots(1, 2, figsize=(12, 4.5))
    _line_chart(
        axes[0],
        scenario_frame,
        "median_execution_time_ms",
        "Median der Ausführungszeit (ms)",
        error_columns=("q1_execution_time_ms", "q3_execution_time_ms"),
    )
    _line_chart(
        axes[1],
        scenario_frame,
        "docs_examined_per_returned",
        "Untersuchte Dokumente pro Ergebnis",
    )
    axes[0].set_title("Zeitverhalten")
    axes[1].set_title("Strukturelle Effizienz")
    figure.suptitle("Q1-eng – Preisbereich und Sortierung", fontsize=15, fontweight="bold")
    figure.tight_layout()
    return figure


def _esr_figure(pyplot, frame):
    scenario_frame = frame[frame["scenario"] == "q3_common"]
    figure, axes = pyplot.subplots(1, 3, figsize=(16, 4.8))
    for axis, column, label in (
        (axes[0], "median_execution_time_ms", "Median der Zeit (ms)"),
        (axes[1], "median_total_docs_examined", "Untersuchte Dokumente"),
        (axes[2], "median_total_keys_examined", "Untersuchte Indexschlüssel"),
    ):
        _line_chart(
            axis,
            scenario_frame,
            column,
            label,
            error_columns=(
                ("q1_execution_time_ms", "q3_execution_time_ms")
                if column == "median_execution_time_ms"
                else None
            ),
        )
    axes[0].set_title("Laufzeit")
    axes[1].set_title("Dokumentarbeit")
    axes[2].set_title("Indexarbeit")
    figure.suptitle("Q3-häufig – Markenfilter und Indexwiederverwendung", fontsize=15, fontweight="bold")
    figure.tight_layout()
    return figure


def _multikey_figure(pyplot, frame, prevalence_by_scenario):
    scenarios = ["q2_common", "q2_rare"]
    selected = frame[frame["scenario"].isin(scenarios)]
    largest_rows = _largest_scale_rows(selected)
    figure, axes = pyplot.subplots(1, 2, figsize=(13, 4.8))
    _variant_bars(
        axes[0],
        largest_rows,
        "median_execution_time_ms",
        "Median der Ausführungszeit (ms)",
        prevalence_by_scenario,
    )
    _variant_bars(
        axes[1],
        largest_rows,
        "docs_examined_per_returned",
        "Untersuchte Dokumente pro Ergebnis",
        prevalence_by_scenario,
    )
    axes[0].set_title("Zeitlicher Effekt")
    axes[1].set_title("Struktureller Effekt")
    figure.suptitle(
        "Q2 – Multikey-Index im Selektivitätsvergleich",
        fontsize=15,
        fontweight="bold",
    )
    figure.tight_layout()
    return figure


def _partial_figure(pyplot, pandas, frame, analysis: AnalysisResult):
    scenario_frame = frame[frame["scenario"] == "q4_product_lookup"]
    largest_rows = _largest_scale_rows(scenario_frame)
    observations = pandas.DataFrame([item.to_dict() for item in analysis.index_observations])
    figure, axes = pyplot.subplots(1, 3, figsize=(16, 4.8))
    _strategy_bars(
        axes[0],
        largest_rows,
        "median_total_docs_examined",
        "Untersuchte Dokumente",
        log_scale=True,
    )
    if observations.empty:
        _missing_panel(axes[1], "Indexgröße nicht erhoben")
        _missing_panel(axes[2], "Erstellungsdauer nicht erhoben")
    else:
        relevant = observations[
            observations["strategy"].isin(["B", "L", "W1", "W2"])
        ]
        if relevant.empty:
            _missing_panel(axes[1], "Vergleichsindizes nicht erhoben")
            _missing_panel(axes[2], "Vergleichsindizes nicht erhoben")
        else:
            largest_count = relevant["document_count"].max()
            relevant = relevant[relevant["document_count"] == largest_count]
            per_application = (
                relevant.groupby(["scenario", "strategy"], as_index=False)
                .agg(
                    set_total_size_bytes=("set_total_size_bytes", "median"),
                    build_time_ms=("build_time_ms", "sum"),
                )
            )
            grouped = (
                per_application.groupby("strategy", as_index=False)
                .agg(
                    set_total_size_bytes=("set_total_size_bytes", "median"),
                    build_time_ms=("build_time_ms", "median"),
                )
            )
            grouped["size_mib"] = grouped["set_total_size_bytes"] / (1024 * 1024)
            _strategy_bars(axes[1], grouped, "size_mib", "Indexgröße (MiB)")
            _strategy_bars(
                axes[2],
                grouped,
                "build_time_ms",
                "Median der Erstellungsdauer (ms)",
            )
    axes[0].set_title("Query-Arbeit")
    axes[1].set_title("Speicherbedarf")
    axes[2].set_title("Indexaufbau")
    figure.suptitle(
        "Q4 und Gesamtindexspeicher der vollständigen Sets",
        fontsize=15,
        fontweight="bold",
    )
    figure.tight_layout()
    return figure


def _line_chart(
    axis,
    frame,
    value_column: str,
    ylabel: str,
    *,
    error_columns: tuple[str, str] | None = None,
) -> None:
    if frame.empty:
        _missing_panel(axis, "Keine Messdaten")
        return
    for strategy in frame["strategy"].drop_duplicates():
        rows = frame[frame["strategy"] == strategy].sort_values("document_count")
        x = rows["document_count"].to_numpy(dtype=float)
        y = rows[value_column].to_numpy(dtype=float)
        plotted_y = (
            [max(value, 0.1) for value in y]
            if value_column == "median_execution_time_ms"
            else y
        )
        color = STRATEGY_COLORS.get(strategy, "#333333")
        axis.plot(
            x,
            plotted_y,
            marker="o",
            linewidth=2,
            color=color,
            label=STRATEGY_LABELS.get(strategy, strategy),
        )
        if error_columns and all(column in rows for column in error_columns):
            lower = rows[error_columns[0]].to_numpy(dtype=float)
            upper = rows[error_columns[1]].to_numpy(dtype=float)
            if value_column == "median_execution_time_ms":
                lower = [max(value, 0.1) for value in lower]
                upper = [max(value, 0.1) for value in upper]
            axis.fill_between(x, lower, upper, color=color, alpha=0.15)
    axis.set_xlabel("Dokumentanzahl")
    axis.set_ylabel(ylabel)
    axis.grid(alpha=0.25)
    axis.legend(fontsize=8)
    _use_log_if_needed(axis, frame[value_column].tolist())


def _variant_bars(
    axis,
    frame,
    value_column: str,
    ylabel: str,
    prevalence_by_scenario: dict[str, float],
) -> None:
    if frame.empty:
        _missing_panel(axis, "Selektivitätsvergleich nicht erhoben")
        return
    variants = ["q2_common", "q2_rare"]
    labels = []
    for scenario, name, qualifier in (
        ("q2_common", "outdoor", "häufig"),
        ("q2_rare", "limited", "selten"),
    ):
        baseline = frame[
            (frame["scenario"] == scenario) & (frame["strategy"].isin(["B", "baseline_none"]))
        ]
        fallback_prevalence = (
            float(baseline.iloc[0]["median_n_returned"])
            / float(baseline.iloc[0]["document_count"])
            if not baseline.empty
            else 0.0
        )
        prevalence = prevalence_by_scenario.get(scenario, fallback_prevalence)
        labels.append(f"{name}\n({qualifier}, {prevalence:.1%})")
    strategies = list(frame["strategy"].drop_duplicates())
    width = 0.8 / max(len(strategies), 1)
    for index, strategy in enumerate(strategies):
        raw_values = []
        strategy_rows = []
        for scenario in variants:
            rows = frame[(frame["scenario"] == scenario) & (frame["strategy"] == strategy)]
            strategy_rows.append(rows)
            raw_values.append(float(rows.iloc[0][value_column]) if not rows.empty else 0.0)
        values = (
            [max(value, 0.1) for value in raw_values]
            if value_column == "median_execution_time_ms"
            else raw_values
        )
        center_offset = index - (len(strategies) - 1) / 2
        positions = [item + center_offset * width for item in range(len(variants))]
        bars = axis.bar(
            positions,
            values,
            width,
            label=STRATEGY_LABELS.get(strategy, strategy),
            color=STRATEGY_COLORS.get(strategy, "#333333"),
            yerr=(
                [
                    [
                        max(
                            raw_value
                            - float(rows.iloc[0]["q1_execution_time_ms"]),
                            0,
                        )
                        if not rows.empty
                        else 0
                        for rows, raw_value in zip(strategy_rows, raw_values)
                    ],
                    [
                        max(
                            float(rows.iloc[0]["q3_execution_time_ms"])
                            - raw_value,
                            0,
                        )
                        if not rows.empty
                        else 0
                        for rows, raw_value in zip(strategy_rows, raw_values)
                    ],
                ]
                if value_column == "median_execution_time_ms"
                else None
            ),
            capsize=3 if value_column == "median_execution_time_ms" else 0,
        )
        if value_column == "median_execution_time_ms":
            for bar, raw_value in zip(bars, raw_values):
                if raw_value < 1:
                    axis.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height(),
                        "<1 ms",
                        ha="center",
                        va="bottom",
                        fontsize=8,
                    )
    axis.set_xticks(range(len(variants)), labels)
    axis.set_ylabel(ylabel)
    axis.grid(axis="y", alpha=0.25)
    axis.legend(fontsize=8)
    _use_log_if_needed(axis, frame[value_column].tolist())


def _observed_tag_prevalence(analysis: AnalysisResult) -> dict[str, float]:
    seed_summaries = analysis.manifest.get("seed_summaries", {})
    if not seed_summaries:
        return {}
    largest = max(
        seed_summaries.values(),
        key=lambda summary: int(summary.get("document_count", 0)),
    )
    document_count = max(int(largest.get("document_count", 0)), 1)
    tag_counts = largest.get("tag_counts", {})
    return {
        "q2_common": int(tag_counts.get("outdoor", 0)) / document_count,
        "q2_rare": int(tag_counts.get("limited", 0)) / document_count,
    }


def _strategy_bars(
    axis,
    frame,
    value_column: str,
    ylabel: str,
    *,
    log_scale: bool = False,
) -> None:
    if frame.empty:
        _missing_panel(axis, "Keine Messdaten")
        return
    strategies = list(frame["strategy"])
    values = [float(value) for value in frame[value_column]]
    axis.bar(
        range(len(strategies)),
        values,
        color=[STRATEGY_COLORS.get(strategy, "#333333") for strategy in strategies],
    )
    axis.set_xticks(
        range(len(strategies)),
        [STRATEGY_LABELS.get(strategy, strategy) for strategy in strategies],
        rotation=12,
        ha="right",
    )
    axis.set_ylabel(ylabel)
    axis.grid(axis="y", alpha=0.25)
    if log_scale:
        _use_log_if_needed(axis, values)


def _largest_scale_rows(frame):
    if frame.empty:
        return frame
    return frame[frame["document_count"] == frame["document_count"].max()]


def _use_log_if_needed(axis, values: list[float]) -> None:
    positive = [float(value) for value in values if float(value) > 0]
    if positive and max(positive) / min(positive) >= 100:
        axis.set_yscale("log")
        axis.text(
            0.99,
            0.97,
            "logarithmische Skala",
            transform=axis.transAxes,
            ha="right",
            va="top",
            fontsize=7,
            color="#555555",
        )


def _missing_panel(axis, message: str) -> None:
    axis.text(0.5, 0.5, message, ha="center", va="center", transform=axis.transAxes)
    axis.set_xticks([])
    axis.set_yticks([])


def _require_visual_dependencies() -> tuple[Any, Any]:
    os.environ.setdefault(
        "MPLCONFIGDIR",
        str(Path(tempfile.gettempdir()) / "mongodb-indexing-matplotlib"),
    )
    try:
        pandas = importlib.import_module("pandas")
        pyplot = importlib.import_module("matplotlib.pyplot")
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "Visualisierungsabhängigkeiten fehlen. Installiere pip install -e .[visual] "
            "oder pip install -e .[all]."
        ) from exc
    return pandas, pyplot
