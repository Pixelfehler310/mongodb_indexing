import os

import pytest


def pytest_addoption(parser) -> None:
    parser.addoption(
        "--run-mongo",
        action="store_true",
        default=False,
        help="run tests that require the local MongoDB container",
    )


def pytest_collection_modifyitems(config, items) -> None:
    enabled = config.getoption("--run-mongo") or os.getenv("RUN_MONGO_TESTS") == "1"
    if enabled:
        return
    skip = pytest.mark.skip(
        reason="requires MongoDB; pass --run-mongo or set RUN_MONGO_TESTS=1",
    )
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)
