from __future__ import annotations

from typing import Any

from mongodb_indexing_lab.config import Settings


class MissingDependencyError(RuntimeError):
    """Raised when an optional runtime dependency is not installed."""


def _require_pymongo():
    try:
        from pymongo import MongoClient
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise MissingDependencyError(
            "pymongo is required for MongoDB commands. Install dependencies with "
            "pip install -e .[mongo] or pip install -e .[all]."
        ) from exc
    return MongoClient


def get_mongo_client(settings: Settings):
    mongo_client = _require_pymongo()
    return mongo_client(
        settings.mongo_uri,
        connectTimeoutMS=settings.mongo_connect_timeout_ms,
        serverSelectionTimeoutMS=settings.mongo_server_selection_timeout_ms,
        tz_aware=True,
    )


def get_database(client: Any, settings: Settings):
    return client[settings.database_name]


def get_collection(client: Any, settings: Settings):
    return get_database(client, settings)[settings.collection_name]


def get_server_info(client: Any) -> dict[str, Any]:
    client.admin.command("ping")
    return client.server_info()


def collection_stats(collection: Any) -> dict[str, Any]:
    try:
        return collection.database.command({"collStats": collection.name})
    except Exception:
        return {}


def clear_plan_cache(collection: Any) -> None:
    try:
        collection.database.command({"planCacheClear": collection.name})
    except Exception:
        return
