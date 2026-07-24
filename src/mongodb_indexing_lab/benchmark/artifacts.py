from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import json
from pathlib import Path
import subprocess
from typing import Any
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class ArtifactLayout:
    run_id: str
    root: Path
    raw_explain_dir: Path
    metrics_dir: Path
    charts_dir: Path
    report_dir: Path
    logs_dir: Path
    manifest_path: Path

    def raw_explain_path(self, scale_name: str, scenario_name: str, strategy_name: str, repetition: int) -> Path:
        return (
            self.raw_explain_dir
            / scale_name
            / scenario_name
            / strategy_name
            / f"rep_{repetition}.json"
        )


def create_artifact_layout(artifact_root: Path, profile_name: str) -> ArtifactLayout:
    started_at = datetime.now(UTC)
    run_id = (
        f"{started_at.strftime('%Y-%m-%d_%H%M%S_%f')}_{profile_name}_{uuid4().hex[:8]}"
    )
    root = artifact_root / run_id
    raw_explain_dir = root / "raw_explain"
    metrics_dir = root / "metrics"
    charts_dir = root / "charts"
    report_dir = root / "report"
    logs_dir = root / "logs"
    for directory in (raw_explain_dir, metrics_dir, charts_dir, report_dir, logs_dir):
        directory.mkdir(parents=True, exist_ok=True)
    return ArtifactLayout(
        run_id=run_id,
        root=root,
        raw_explain_dir=raw_explain_dir,
        metrics_dir=metrics_dir,
        charts_dir=charts_dir,
        report_dir=report_dir,
        logs_dir=logs_dir,
        manifest_path=root / "manifest.json",
    )


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=_json_default), encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_manifest(layout: ArtifactLayout, manifest: dict[str, Any]) -> None:
    write_json(layout.manifest_path, manifest)


def mark_run_successful(layout: ArtifactLayout) -> None:
    latest_path = layout.root.parent / "latest.txt"
    temporary_path = layout.root.parent / f".latest-{layout.run_id}.tmp"
    temporary_path.write_text(layout.run_id, encoding="utf-8")
    temporary_path.replace(latest_path)


def resolve_run_directory(artifact_root: Path, *, run_id: str | None = None, latest: bool = False) -> Path:
    artifact_root.mkdir(parents=True, exist_ok=True)
    if run_id:
        target = artifact_root / run_id
        if not target.exists():
            raise FileNotFoundError(f"Run '{run_id}' was not found in {artifact_root}.")
        return target
    if latest:
        latest_path = artifact_root / "latest.txt"
        if not latest_path.exists():
            raise FileNotFoundError("No latest benchmark run pointer exists yet.")
        latest_run_id = latest_path.read_text(encoding="utf-8").strip()
        target = artifact_root / latest_run_id
        if not target.exists():
            raise FileNotFoundError(f"Latest run '{latest_run_id}' no longer exists.")
        return target
    runs = sorted((path for path in artifact_root.iterdir() if path.is_dir()), reverse=True)
    if not runs:
        raise FileNotFoundError(f"No benchmark runs found in {artifact_root}.")
    return runs[0]


def get_git_commit() -> str | None:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return None
    return completed.stdout.strip() or None


def get_git_dirty_state() -> bool | None:
    try:
        completed = subprocess.run(
            ["git", "status", "--porcelain"],
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return None
    return bool(completed.stdout.strip())


def _json_default(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"Object of type {type(value)!r} is not JSON serializable")
