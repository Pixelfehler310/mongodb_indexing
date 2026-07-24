from pathlib import Path
import re
import shutil

import pytest

from mongodb_indexing_lab.visualize import generate_visual_report


@pytest.mark.skipif(shutil.which("python") is None, reason="Python runtime missing")
def test_chart_generator_writes_non_empty_outputs(tmp_path: Path) -> None:
    pandas = pytest.importorskip("pandas")
    pytest.importorskip("matplotlib")
    _ = pandas
    run_directory = tmp_path / "demo_run"
    (run_directory / "metrics").mkdir(parents=True)
    (run_directory / "report").mkdir(parents=True)
    (run_directory / "charts").mkdir(parents=True)
    (run_directory / "manifest.json").write_text(
        '{"run_id":"demo","profile":"smoke","mongo_version":"8.0","config":{"random_seed":42},"scales":{"tiny":1000},"warmups":0,"repetitions":1}',
        encoding="utf-8",
    )
    shutil.copy(
        Path("tests/fixtures/metrics/results.csv"),
        run_directory / "metrics" / "results.csv",
    )

    outputs = generate_visual_report(run_directory)

    assert outputs["laufzeit_uebersicht_png"].exists()
    assert outputs["laufzeit_uebersicht_svg"].exists()
    assert outputs["dashboard_html"].exists()
    assert outputs["summary_markdown"].exists()
    assert outputs["hypothesis_assessment_json"].exists()
    assert outputs["laufzeit_uebersicht_png"].stat().st_size > 0
    dashboard_html = outputs["dashboard_html"].read_text(encoding="utf-8")
    assert 'lang="de"' in dashboard_html
    assert "Hypothesenbewertung" in dashboard_html
    assert "Run-Konfiguration und Reproduzierbarkeit" in dashboard_html
    assert "Zufallsseed" in dashboard_html
    assert "Abbildung laufzeit uebersicht" in dashboard_html
    assert "Indexbeobachtungen (CSV)" not in dashboard_html
    assert re.search(r'<script[^>]+src=["\']https?://', dashboard_html) is None
