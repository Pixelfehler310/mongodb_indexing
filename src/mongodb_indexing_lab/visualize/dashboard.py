from __future__ import annotations

from html import escape
import importlib
from pathlib import Path

from mongodb_indexing_lab.benchmark.analysis import AnalysisResult
from mongodb_indexing_lab.visualize.charts import (
    SCENARIO_TITLES,
    STRATEGY_COLORS,
    STRATEGY_LABELS,
)


def generate_dashboard(
    run_directory: Path,
    chart_paths: dict[str, Path],
    analysis: AnalysisResult,
) -> Path:
    plotly_graph, plotly_io = _require_plotly()
    manifest = analysis.manifest
    scenario_sections: list[str] = []
    include_plotly = True
    scenarios = list(dict.fromkeys(row.scenario for row in analysis.rows))
    for scenario in scenarios:
        summary_rows = [
            row for row in analysis.summary_rows if row["scenario"] == scenario
        ]
        figure = plotly_graph.Figure()
        strategies = list(dict.fromkeys(row["strategy"] for row in summary_rows))
        for strategy in strategies:
            rows = sorted(
                (row for row in summary_rows if row["strategy"] == strategy),
                key=lambda row: row["document_count"],
            )
            figure.add_trace(
                plotly_graph.Scatter(
                    x=[row["document_count"] for row in rows],
                    y=[row["median_execution_time_ms"] for row in rows],
                    mode="lines+markers",
                    name=STRATEGY_LABELS.get(strategy, strategy),
                    line={"color": STRATEGY_COLORS.get(strategy, "#333333")},
                    customdata=[
                        [
                            row["median_total_docs_examined"],
                            row["median_total_keys_examined"],
                            row["median_n_returned"],
                            row["docs_examined_per_returned"],
                        ]
                        for row in rows
                    ],
                    hovertemplate=(
                        "Dokumente: %{x:,}<br>Zeit: %{y} ms"
                        "<br>Docs untersucht: %{customdata[0]:,}"
                        "<br>Keys untersucht: %{customdata[1]:,}"
                        "<br>Ergebnisse: %{customdata[2]:,}"
                        "<br>Docs/Ergebnis: %{customdata[3]:.2f}<extra></extra>"
                    ),
                    error_y={
                        "type": "data",
                        "symmetric": False,
                        "array": [
                            row["q3_execution_time_ms"]
                            - row["median_execution_time_ms"]
                            for row in rows
                        ],
                        "arrayminus": [
                            row["median_execution_time_ms"]
                            - row["q1_execution_time_ms"]
                            for row in rows
                        ],
                        "visible": True,
                    },
                )
            )
        figure.update_layout(
            template="plotly_white",
            height=430,
            margin={"l": 60, "r": 20, "t": 50, "b": 60},
            title=SCENARIO_TITLES.get(scenario, scenario),
            xaxis_title="Dokumentanzahl",
            yaxis_title="Median der Ausführungszeit (ms)",
            legend_title="Strategie",
        )
        figure_html = plotly_io.to_html(
            figure,
            full_html=False,
            include_plotlyjs=True if include_plotly else False,
            config={"displaylogo": False, "responsive": True},
        )
        include_plotly = False
        scenario_sections.append(
            f'<section class="scenario" data-scenario="{escape(scenario)}">'
            f"{figure_html}</section>"
        )

    assessment_rows = "".join(
        "<tr>"
        f"<td>{escape(item.hypothesis_id)}</td>"
        f"<td>{escape(item.title)}</td>"
        f'<td><span class="status {escape(_status_class(item.status))}">'
        f"{escape(item.status)}</span></td>"
        f"<td>{escape(item.evidence)}</td>"
        "</tr>"
        for item in analysis.assessments
    )
    warnings = [*manifest.get("warnings", []), *analysis.warnings]
    expected_rows = (
        len(manifest.get("scales", {}))
        * sum(len(items) for items in manifest.get("strategies", {}).values())
        * int(manifest.get("repetitions", 0))
    )
    if expected_rows and len(analysis.rows) != expected_rows:
        warnings.append(
            f"Messmatrix unvollständig: {len(analysis.rows)} von "
            f"{expected_rows} erwarteten Zeilen vorhanden."
        )
    warning_html = (
        "<ul>" + "".join(f"<li>{escape(str(item))}</li>" for item in warnings) + "</ul>"
        if warnings
        else "<p>Keine methodischen Warnungen protokolliert.</p>"
    )
    options = "".join(
        f'<option value="{escape(scenario)}">'
        f"{escape(SCENARIO_TITLES.get(scenario, scenario))}</option>"
        for scenario in scenarios
    )
    raw_links = _raw_explain_links(run_directory, analysis)
    environment = manifest.get("environment", {})
    limits = environment.get("declared_docker_limits", {})
    reproducibility_rows = _reproducibility_rows(manifest)
    artifact_links = _artifact_links(chart_paths, analysis)
    html = f"""<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>MongoDB-Index-Benchmark</title>
  <style>
    :root {{ --ink:#172033; --muted:#667085; --line:#d9e0ea; --paper:#fff; --wash:#f5f7fb; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--wash); color:var(--ink); font-family:Inter,Segoe UI,Arial,sans-serif; }}
    main {{ max-width:1240px; margin:auto; padding:32px 24px 64px; }}
    header {{ background:linear-gradient(135deg,#102a43,#176b87); color:white; padding:30px; border-radius:18px; }}
    header p {{ max-width:800px; color:#dcecf4; }}
    .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:20px 0; }}
    .card, section.panel {{ background:var(--paper); border:1px solid var(--line); border-radius:14px; padding:18px; }}
    .card strong {{ display:block; font-size:1.25rem; margin-top:5px; }}
    h2 {{ margin-top:34px; }}
    table {{ width:100%; border-collapse:collapse; background:white; }}
    th,td {{ text-align:left; padding:11px; border-bottom:1px solid var(--line); vertical-align:top; }}
    th {{ background:#edf2f7; }}
    .status {{ display:inline-block; border-radius:999px; padding:4px 10px; font-weight:700; white-space:nowrap; }}
    .ok {{ background:#d9f5e8; color:#116149; }}
    .mixed {{ background:#fff0cc; color:#8a5700; }}
    .no {{ background:#fde1e1; color:#9d2727; }}
    select {{ padding:10px 12px; border:1px solid var(--line); border-radius:8px; background:white; min-width:310px; }}
    .scenario {{ display:none; background:white; border:1px solid var(--line); border-radius:14px; margin-top:14px; }}
    .scenario.active {{ display:block; }}
    a {{ color:#0969a8; }}
    .links {{ display:flex; flex-wrap:wrap; gap:14px; }}
    .repro {{ display:grid; grid-template-columns:minmax(180px,260px) 1fr; gap:8px 18px; }}
    .repro dt {{ font-weight:700; }}
    .repro dd {{ margin:0; overflow-wrap:anywhere; }}
    code {{ background:#edf2f7; padding:2px 5px; border-radius:4px; color:var(--ink); }}
  </style>
</head>
<body>
<main>
  <header>
    <div>Reproduzierbarer Praxisbericht</div>
    <h1>MongoDB-Index-Benchmark</h1>
    <p>Interaktive Auswertung von Query Shape, Selektivität und Indexstrategie.
       Strukturmetriken aus <code>explain("executionStats")</code> werden gemeinsam
       mit wiederholten Laufzeitmessungen betrachtet.</p>
  </header>
  <div class="cards">
    <div class="card">Run<strong>{escape(str(manifest.get("run_id", "unbekannt")))}</strong></div>
    <div class="card">Profil<strong>{escape(str(manifest.get("profile", "unbekannt")))}</strong></div>
    <div class="card">MongoDB<strong>{escape(str(manifest.get("mongo_version", "unbekannt")))}</strong></div>
    <div class="card">Messzeilen<strong>{len(analysis.rows)}</strong></div>
    <div class="card">Docker-Limit<strong>{escape(str(limits.get("cpus") or "nicht deklariert"))} CPU /
      {escape(str(limits.get("memory_mb") or "–"))} MiB</strong></div>
  </div>
  <h2>Run-Konfiguration und Reproduzierbarkeit</h2>
  <section class="panel"><dl class="repro">{reproducibility_rows}</dl></section>
  <h2>Hypothesenbewertung</h2>
  <section class="panel">
    <table><thead><tr><th>ID</th><th>Hypothese</th><th>Status</th><th>Kernevidenz</th></tr></thead>
    <tbody>{assessment_rows}</tbody></table>
  </section>
  <h2>Interaktive Szenarien</h2>
  <label for="scenario-picker">Szenario auswählen: </label>
  <select id="scenario-picker">{options}</select>
  {''.join(scenario_sections)}
  <h2>Methodische Hinweise</h2>
  <section class="panel">{warning_html}</section>
  <h2>Artefakte</h2>
  <section class="panel links">
    <a href="../manifest.json">Manifest</a>
    <a href="../metrics/results.csv">Rohmetriken (CSV)</a>
    <a href="../metrics/summary_by_scenario.csv">Aggregation (CSV)</a>
    <a href="../analysis/hypothesis_assessment.json">Hypothesen (JSON)</a>
    {artifact_links}
    {raw_links}
  </section>
</main>
<script>
  const picker = document.getElementById("scenario-picker");
  const sections = [...document.querySelectorAll(".scenario")];
  function showScenario(value) {{
    sections.forEach(section => section.classList.toggle("active", section.dataset.scenario === value));
    window.dispatchEvent(new Event("resize"));
  }}
  picker.addEventListener("change", event => showScenario(event.target.value));
  if (picker.options.length) showScenario(picker.options[0].value);
</script>
</body>
</html>"""
    output_path = run_directory / "report" / "dashboard.html"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path


def _raw_explain_links(run_directory: Path, analysis: AnalysisResult) -> str:
    links: list[str] = []
    seen: set[str] = set()
    for row in analysis.rows:
        if row.scenario in seen or not row.raw_explain_path:
            continue
        seen.add(row.scenario)
        raw_path = Path(row.raw_explain_path)
        try:
            relative = raw_path.resolve().relative_to(run_directory.resolve())
            href = "../" + relative.as_posix()
        except (OSError, ValueError):
            continue
        label = SCENARIO_TITLES.get(row.scenario, row.scenario)
        links.append(f'<a href="{escape(href)}">Explain {escape(label)}</a>')
    return "".join(links)


def _reproducibility_rows(manifest: dict) -> str:
    environment = manifest.get("environment", {})
    packages = environment.get("packages", {})
    fields = [
        ("Start", manifest.get("started_at", "nicht erhoben")),
        ("Ende", manifest.get("finished_at", "nicht erhoben")),
        ("Betriebssystem", environment.get("platform", "nicht erhoben")),
        ("Prozessor", environment.get("processor", "nicht erhoben")),
        ("Logische CPUs", environment.get("logical_cpu_count", "nicht erhoben")),
        ("Python", manifest.get("python_version", "nicht erhoben")),
        ("Projektpaket", manifest.get("package_version", "nicht erhoben")),
        (
            "Paketversionen",
            ", ".join(f"{name} {value}" for name, value in sorted(packages.items()))
            or "nicht erhoben",
        ),
        ("Git-Commit", manifest.get("git_commit_if_available", "nicht erhoben")),
        ("Git-Dirty", manifest.get("git_dirty_if_available", "nicht erhoben")),
        ("Zufallsseed", manifest.get("config", {}).get("random_seed", "nicht erhoben")),
        (
            "Skalen",
            ", ".join(
                f"{name}={count:,}"
                for name, count in manifest.get("scales", {}).items()
            )
            or "nicht erhoben",
        ),
        ("Warmups", manifest.get("warmups", "nicht erhoben")),
        ("Messwiederholungen", manifest.get("repetitions", "nicht erhoben")),
        (
            "Strategiematrix",
            "; ".join(
                f"{scenario}: {', '.join(strategies)}"
                for scenario, strategies in manifest.get("strategies", {}).items()
            )
            or "nicht erhoben",
        ),
    ]
    return "".join(
        f"<dt>{escape(str(label))}</dt><dd>{escape(str(value))}</dd>"
        for label, value in fields
    )


def _artifact_links(
    chart_paths: dict[str, Path],
    analysis: AnalysisResult,
) -> str:
    links = [
        f'<a href="../charts/{escape(path.name)}">'
        f"Abbildung {escape(path.stem.replace('_', ' '))}</a>"
        for key, path in chart_paths.items()
        if key.endswith("_svg")
    ]
    if analysis.index_observations:
        links.append(
            '<a href="../metrics/index_observations.csv">'
            "Indexbeobachtungen (CSV)</a>"
        )
    return "".join(links)


def _status_class(status: str) -> str:
    if status == "unterstützt":
        return "ok"
    if status == "gemischt":
        return "mixed"
    return "no"


def _require_plotly():
    try:
        graph_objects = importlib.import_module("plotly.graph_objects")
        plotly_io = importlib.import_module("plotly.io")
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "Plotly fehlt. Installiere pip install -e .[visual] oder pip install -e .[all]."
        ) from exc
    return graph_objects, plotly_io
