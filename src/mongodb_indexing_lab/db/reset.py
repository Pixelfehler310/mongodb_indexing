from __future__ import annotations

from typing import Any

from mongodb_indexing_lab.config import Settings


def drop_benchmark_database(client: Any, settings: Settings) -> None:
    client.drop_database(settings.database_name)
