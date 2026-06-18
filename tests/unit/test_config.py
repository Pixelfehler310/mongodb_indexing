from pathlib import Path

from mongodb_indexing_lab.config import load_settings


def test_load_settings_uses_defaults_when_no_overrides(tmp_path: Path) -> None:
    settings = load_settings(env={}, env_file=tmp_path / ".env")

    assert settings.mongo_uri == "mongodb://localhost:27017"
    assert settings.database_name == "mongodb_indexing_lab"
    assert settings.random_seed == 42


def test_load_settings_prefers_environment_over_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "MONGODB_INDEXING_DATABASE_NAME=from_file\n"
        "MONGODB_INDEXING_RANDOM_SEED=12\n",
        encoding="utf-8",
    )

    settings = load_settings(
        env={
            "MONGODB_INDEXING_DATABASE_NAME": "from_env",
            "MONGODB_INDEXING_RANDOM_SEED": "21",
        },
        env_file=env_file,
    )

    assert settings.database_name == "from_env"
    assert settings.random_seed == 21


def test_load_settings_prefers_cli_overrides(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("MONGODB_INDEXING_RANDOM_SEED=12\n", encoding="utf-8")

    settings = load_settings(
        env={"MONGODB_INDEXING_RANDOM_SEED": "21"},
        env_file=env_file,
        overrides={"random_seed": 99},
    )

    assert settings.random_seed == 99