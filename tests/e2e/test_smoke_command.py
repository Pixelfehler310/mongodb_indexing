import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


@pytest.mark.e2e
def test_cli_help_succeeds() -> None:
    if shutil.which(sys.executable) is None:
        pytest.skip("Python executable is unavailable")

    completed = subprocess.run(
        [sys.executable, "-m", "mongodb_indexing_lab", "--help"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0
    assert "benchmark" in completed.stdout


@pytest.mark.e2e
@pytest.mark.integration
def test_smoke_benchmark_produces_complete_artifact_contract(tmp_path: Path) -> None:
    environment = dict(os.environ)
    environment["MONGODB_INDEXING_ARTIFACT_ROOT"] = str(tmp_path / "runs")
    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "mongodb_indexing_lab",
            "benchmark",
            "--profile",
            "smoke",
        ],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )

    assert completed.returncode == 0, completed.stderr or completed.stdout
    latest = (tmp_path / "runs" / "latest.txt").read_text(encoding="utf-8")
    run = tmp_path / "runs" / latest
    assert (run / "metrics" / "results.csv").exists()
    assert (run / "metrics" / "index_observations.csv").exists()
    assert (run / "metrics" / "index_observations.json").exists()
    assert (run / "analysis" / "comparison_assessment.json").exists()
    assert (run / "analysis" / "comparison_assessment.csv").exists()
    assert (run / "metrics" / "write_results.csv").exists()
    assert (run / "report" / "dashboard.html").exists()
    with (run / "metrics" / "results.csv").open(
        encoding="utf-8",
        newline="",
    ) as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 28
    assert len({(row["scenario"], row["strategy"]) for row in rows}) == 28
    assert len(list((run / "raw_explain").rglob("*.json"))) == 28
    assert len(list((run / "charts").glob("*.png"))) == 5
    assert len(list((run / "charts").glob("*.svg"))) == 5
