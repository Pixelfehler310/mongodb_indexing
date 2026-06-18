#!/usr/bin/env bash
set -euo pipefail

command_name="${1:-}"
argument="${2:-}"

case "$command_name" in
  setup)
    python -m venv .venv
    ./.venv/bin/python -m pip install --upgrade pip
    ./.venv/bin/python -m pip install -e .[dev,all]
    ;;
  mongo-up)
    docker compose up -d mongo
    ;;
  mongo-down)
    docker compose down
    ;;
  test)
    ./.venv/bin/python -m pytest tests/unit
    ;;
  smoke)
    ./.venv/bin/python -m mongodb_indexing_lab benchmark --profile smoke
    ;;
  benchmark)
    test -n "$argument"
    ./.venv/bin/python -m mongodb_indexing_lab benchmark --profile "$argument"
    ;;
  visualize)
    if [ "$argument" = "latest" ]; then
      ./.venv/bin/python -m mongodb_indexing_lab visualize --latest
    else
      test -n "$argument"
      ./.venv/bin/python -m mongodb_indexing_lab visualize --run-id "$argument"
    fi
    ;;
  *)
    echo "Supported commands: setup, mongo-up, mongo-down, test, smoke, benchmark, visualize" >&2
    exit 1
    ;;
esac
