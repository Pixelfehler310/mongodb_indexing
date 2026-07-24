#!/usr/bin/env bash
set -euo pipefail

command_name="${1:-}"
argument="${2:-}"

compose() {
  if command -v docker-compose >/dev/null 2>&1; then
    docker-compose "$@"
  else
    docker compose "$@"
  fi
}

case "$command_name" in
  setup)
    python -m venv .venv
    ./.venv/bin/python -m pip install --upgrade pip
    ./.venv/bin/python -m pip install -e .[dev,all]
    ;;
  mongo-up)
    compose up -d mongo
    ;;
  mongo-benchmark-up)
    compose -f docker-compose.yml -f docker-compose.benchmark.yml up -d mongo
    ;;
  mongo-down)
    compose down
    ;;
  test)
    ./.venv/bin/python -m pytest tests/unit
    ;;
  smoke)
    ./.venv/bin/python -m mongodb_indexing_lab benchmark --profile smoke
    ;;
  benchmark)
    test -n "$argument"
    if [ "$argument" = "seminar" ] || [ "$argument" = "full" ]; then
      MONGODB_INDEXING_DOCKER_CPU_LIMIT=2.0 \
      MONGODB_INDEXING_DOCKER_MEMORY_LIMIT_MB=2048 \
        ./.venv/bin/python -m mongodb_indexing_lab benchmark --profile "$argument"
    else
      ./.venv/bin/python -m mongodb_indexing_lab benchmark --profile "$argument"
    fi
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
    echo "Supported commands: setup, mongo-up, mongo-benchmark-up, mongo-down, test, smoke, benchmark, visualize" >&2
    exit 1
    ;;
esac
