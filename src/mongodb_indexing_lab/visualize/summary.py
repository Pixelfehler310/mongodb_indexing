from __future__ import annotations

from pathlib import Path

from mongodb_indexing_lab.benchmark.analysis import AnalysisResult
from mongodb_indexing_lab.visualize.charts import SCENARIO_TITLES, STRATEGY_LABELS


def generate_summary(
    run_directory: Path,
    chart_paths: dict[str, Path],
    analysis: AnalysisResult,
) -> Path:
    manifest = analysis.manifest
    assessments = "\n".join(
        f"- **{item.comparison_id} – {item.status}:** {item.evidence}"
        for item in analysis.assessments
    )
    observations = "\n".join(_scenario_observations(analysis))
    chart_lines = "\n".join(
        f"- [charts/{path.name}](../charts/{path.name})"
        for key, path in chart_paths.items()
        if key.endswith("_svg")
    )
    warnings = "\n".join(
        f"- {warning}"
        for warning in [*manifest.get("warnings", []), *analysis.warnings]
    ) or "- Keine Warnungen protokolliert."
    content = f"""# Benchmark-Auswertung: {manifest.get("run_id")}

## Versuchskonfiguration

- Profil: {manifest.get("profile")}
- MongoDB-Version: {manifest.get("mongo_version")}
- Zufallsseed: {manifest.get("config", {}).get("random_seed")}
- Skalen: {", ".join(manifest.get("scales", {}).keys())}
- Warmups: {manifest.get("warmups")}
- Messwiederholungen: {manifest.get("repetitions")}
- Messzeilen: {len(analysis.rows)}

## Szenario- und Ressourcenvergleich

{assessments}

## Szenariobefunde

{observations}

## Abbildungen

{chart_lines}

## Methodische Hinweise

{warnings}

Ausführungszeiten werden gemeinsam mit `totalDocsExamined`, `totalKeysExamined`,
`nReturned` und den Planstufen interpretiert. Werte unter 1 ms werden nicht als
unendlicher Beschleunigungsfaktor ausgewiesen.
"""
    output_path = run_directory / "report" / "summary.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def _scenario_observations(analysis: AnalysisResult) -> list[str]:
    lines: list[str] = []
    scenarios = list(dict.fromkeys(row["scenario"] for row in analysis.summary_rows))
    for scenario in scenarios:
        rows = [row for row in analysis.summary_rows if row["scenario"] == scenario]
        largest_count = max(row["document_count"] for row in rows)
        largest = [row for row in rows if row["document_count"] == largest_count]
        values = "; ".join(
            f"{STRATEGY_LABELS.get(row['strategy'], row['strategy'])}: "
            f"{_format_ms(row['median_execution_time_ms'])}, "
            f"{row['median_total_docs_examined']:,} Docs, "
            f"{row['median_total_keys_examined']:,} Keys"
            for row in largest
        )
        lines.append(
            f"- **{SCENARIO_TITLES.get(scenario, scenario)} "
            f"({largest_count:,} Dokumente):** {values}."
        )
    return lines


def _format_ms(value: float) -> str:
    if float(value) < 1:
        return "<1 ms"
    if float(value).is_integer():
        return f"{int(value)} ms"
    return f"{value:.1f} ms"
