# MongoDB Indexing Lab

This repository implements a reproducible MongoDB benchmark lab for comparing the complete index sets B, L, W1, and W2 on a synthetic e-commerce product catalog. Normal `find` latency, separate `explain("executionStats")` structure, complete index storage, and write-batch effort are recorded as distinct evidence.

The CLI uses Rich for terminal orchestration: connection checks render as panels, seed and index commands render as tables, and benchmark runs show scale sections, progress bars, per-query metric lines, generated-artifact tables, and a completion summary.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev,all]
docker compose up -d mongo
python -m mongodb_indexing_lab test-connection
python -m mongodb_indexing_lab benchmark --profile smoke
python -m mongodb_indexing_lab visualize --latest
```

If the Docker Compose plugin is unavailable, use `docker-compose up -d mongo`.
The repository helper scripts detect both command variants.

## Common Commands

```powershell
python -m mongodb_indexing_lab seed --scale tiny --reset
python -m mongodb_indexing_lab indexes list
python -m mongodb_indexing_lab indexes apply --strategy W2
python -m mongodb_indexing_lab explain --scale tiny --scenario q1_narrow --strategy W2
python -m mongodb_indexing_lab benchmark --profile seminar
python -m mongodb_indexing_lab visualize --run-id <run_id>
```

PowerShell helpers are also available:

```powershell
.\scripts\run.ps1 setup
.\scripts\run.ps1 mongo-up
.\scripts\run.ps1 mongo-benchmark-up
.\scripts\run.ps1 test
.\scripts\run.ps1 benchmark smoke
.\scripts\run.ps1 visualize latest
```

`mongo-benchmark-up` starts MongoDB with the optional benchmark override
(2 CPUs, 2 GB RAM). The `seminar` and `full` helper runs record these declared
limits in the manifest.

The Compose image is pinned by digest. In the 2026-08-05 technical pilot that
digest resolved to MongoDB 8.2.11; every run records the observed patch version,
runtime image ID/repo digest, and server startup parameters in its manifest.

MongoDB-backed tests are opt-in:

```powershell
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m pytest --run-mongo
```

## Profiles

- `smoke`: fast end-to-end validation on 1,000 documents.
- `dev`: local feedback on 10,000 documents.
- `seminar`: 1k, 10k, and 100k pilot run with warmups and repeated measurements.
- `full`: frozen reference protocol with three warmups, 30 read repetitions, and ten write repetitions.
- `ci`: lightweight automated health check.

## Output Structure

Each benchmark run writes a timestamped directory under `artifacts/runs/`:

```text
artifacts/
  runs/
    2026-06-17_153000_smoke/
      manifest.json
      analysis/
      raw_explain/
      metrics/
      charts/
      report/
      logs/
```

The important outputs are:

- `metrics/results.csv`: normalized raw benchmark rows.
- `metrics/summary_by_scenario.csv`: medians and scenario-level summaries.
- `metrics/index_observations.csv`: index build durations and sizes.
- `metrics/write_results.csv`: raw insert, stock-update, and price-update timings.
- `analysis/comparison_assessment.json`: scenario-local and resource-local findings without an overall score.
- `raw_explain/...`: one separate explain JSON per scenario and index set.
- `charts/*.png` and `charts/*.svg`: German paper-ready figures.
- `report/summary.md`: generated German seminar-oriented summary.
- `report/dashboard.html`: self-contained interactive Plotly dashboard.

The frozen matrix contains seven read variants across all four complete index
sets. Common/rare tag and brand values expose selectivity effects while every
set shares the same unique `productId` index.

## Notes

- Visualization generation requires `pandas`, `matplotlib`, and `plotly`.
- MongoDB operations require `pymongo` and a running MongoDB instance.
- Terminal presentation uses `rich` and is installed with the core package dependencies.
- Large seminar and full runs are intentionally expensive.
