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