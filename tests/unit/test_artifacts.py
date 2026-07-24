from mongodb_indexing_lab.benchmark.artifacts import (
    create_artifact_layout,
    mark_run_successful,
    write_manifest,
)


def test_run_ids_do_not_collide_and_latest_tracks_only_success(tmp_path) -> None:
    first = create_artifact_layout(tmp_path, "smoke")
    second = create_artifact_layout(tmp_path, "smoke")

    assert first.run_id != second.run_id

    write_manifest(first, {"status": "failed"})
    assert not (tmp_path / "latest.txt").exists()

    write_manifest(second, {"status": "success"})
    mark_run_successful(second)
    assert (tmp_path / "latest.txt").read_text(encoding="utf-8") == second.run_id
