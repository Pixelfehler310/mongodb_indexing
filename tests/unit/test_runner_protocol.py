import pytest

from mongodb_indexing_lab.benchmark.runner import (
    MONGO_IMAGE_REFERENCE,
    _validate_runtime_image,
)


def test_reference_run_rejects_an_unverified_runtime_image() -> None:
    manifest = {"mongo_image_runtime": {"capture_error": "docker unavailable"}, "warnings": []}

    with pytest.raises(RuntimeError, match="could not be matched"):
        _validate_runtime_image(manifest, reference_run=True)


def test_pilot_warns_but_records_an_unverified_runtime_image() -> None:
    manifest = {"mongo_image_runtime": {"repo_digests": []}, "warnings": []}

    _validate_runtime_image(manifest, reference_run=False)

    assert len(manifest["warnings"]) == 1


def test_verified_runtime_image_is_accepted_for_reference_run() -> None:
    manifest = {
        "mongo_image_runtime": {"repo_digests": [MONGO_IMAGE_REFERENCE]},
        "warnings": [],
    }

    _validate_runtime_image(manifest, reference_run=True)

    assert manifest["warnings"] == []
