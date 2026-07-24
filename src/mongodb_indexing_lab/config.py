from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import os
from typing import Any


DEFAULT_ENV_FILE = ".env"


@dataclass(slots=True)
class Settings:
    mongo_uri: str = "mongodb://localhost:27017"
    database_name: str = "mongodb_indexing_lab"
    collection_name: str = "products"
    random_seed: int = 42
    insert_batch_size: int = 1000
    artifact_root: str = "artifacts/runs"
    default_profile: str = "smoke"
    mongo_connect_timeout_ms: int = 3000
    mongo_server_selection_timeout_ms: int = 3000
    docker_cpu_limit: float | None = None
    docker_memory_limit_mb: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def artifact_root_path(self) -> Path:
        return Path(self.artifact_root)


def load_settings(
    *,
    env: dict[str, str] | None = None,
    env_file: str | os.PathLike[str] = DEFAULT_ENV_FILE,
    overrides: dict[str, Any] | None = None,
) -> Settings:
    values = Settings().to_dict()
    values.update(_load_env_file(env_file))
    values.update(_load_environment(env or os.environ))
    if overrides:
        values.update({key: value for key, value in overrides.items() if value is not None})
    return Settings(**_coerce_settings(values))


def _load_env_file(path_like: str | os.PathLike[str]) -> dict[str, str]:
    path = Path(path_like)
    if not path.exists():
        return {}
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return _normalize_env_keys(values)


def _load_environment(env: dict[str, str]) -> dict[str, str]:
    relevant = {
        key: value
        for key, value in env.items()
        if key.startswith("MONGODB_INDEXING_")
    }
    return _normalize_env_keys(relevant)


def _normalize_env_keys(values: dict[str, str]) -> dict[str, str]:
    mapping = {
        "MONGODB_INDEXING_MONGO_URI": "mongo_uri",
        "MONGODB_INDEXING_DATABASE_NAME": "database_name",
        "MONGODB_INDEXING_COLLECTION_NAME": "collection_name",
        "MONGODB_INDEXING_RANDOM_SEED": "random_seed",
        "MONGODB_INDEXING_INSERT_BATCH_SIZE": "insert_batch_size",
        "MONGODB_INDEXING_ARTIFACT_ROOT": "artifact_root",
        "MONGODB_INDEXING_DEFAULT_PROFILE": "default_profile",
        "MONGODB_INDEXING_MONGO_CONNECT_TIMEOUT_MS": "mongo_connect_timeout_ms",
        "MONGODB_INDEXING_MONGO_SERVER_SELECTION_TIMEOUT_MS": "mongo_server_selection_timeout_ms",
        "MONGODB_INDEXING_DOCKER_CPU_LIMIT": "docker_cpu_limit",
        "MONGODB_INDEXING_DOCKER_MEMORY_LIMIT_MB": "docker_memory_limit_mb",
        "mongo_uri": "mongo_uri",
        "database_name": "database_name",
        "collection_name": "collection_name",
        "random_seed": "random_seed",
        "insert_batch_size": "insert_batch_size",
        "artifact_root": "artifact_root",
        "default_profile": "default_profile",
        "mongo_connect_timeout_ms": "mongo_connect_timeout_ms",
        "mongo_server_selection_timeout_ms": "mongo_server_selection_timeout_ms",
        "docker_cpu_limit": "docker_cpu_limit",
        "docker_memory_limit_mb": "docker_memory_limit_mb",
    }
    normalized: dict[str, str] = {}
    for key, value in values.items():
        mapped = mapping.get(key)
        if mapped:
            normalized[mapped] = value
    return normalized


def _coerce_settings(values: dict[str, Any]) -> dict[str, Any]:
    coerced = dict(values)
    for field_name in (
        "random_seed",
        "insert_batch_size",
        "mongo_connect_timeout_ms",
        "mongo_server_selection_timeout_ms",
    ):
        coerced[field_name] = int(coerced[field_name])
    if coerced.get("docker_cpu_limit") not in (None, ""):
        coerced["docker_cpu_limit"] = float(coerced["docker_cpu_limit"])
    else:
        coerced["docker_cpu_limit"] = None
    if coerced.get("docker_memory_limit_mb") not in (None, ""):
        coerced["docker_memory_limit_mb"] = int(coerced["docker_memory_limit_mb"])
    else:
        coerced["docker_memory_limit_mb"] = None
    return coerced


def serialize_settings(settings: Settings) -> dict[str, Any]:
    return settings.to_dict()
