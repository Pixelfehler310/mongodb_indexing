# MongoDB Indexing Lab

This repository implements a reproducible MongoDB benchmark lab for evaluating index strategies on a synthetic e-commerce product catalog. It is designed for seminar-style empirical work: seed deterministic datasets, apply specific index strategies, execute explain-based benchmark scenarios, and generate report-friendly artifacts.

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

## Common Commands

```powershell
python -m mongodb_indexing_lab seed --scale tiny --reset
python -m mongodb_indexing_lab indexes list
python -m mongodb_indexing_lab indexes apply --strategy compound_esr
python -m mongodb_indexing_lab explain --scale tiny --scenario shop_filter_sort --strategy compound_esr
python -m mongodb_indexing_lab benchmark --profile seminar
python -m mongodb_indexing_lab visualize --run-id <run_id>
```

PowerShell helpers are also available:

```powershell
.\scripts\run.ps1 setup
.\scripts\run.ps1 mongo-up
.\scripts\run.ps1 test
.\scripts\run.ps1 benchmark smoke
.\scripts\run.ps1 visualize latest
```

## Profiles

- `smoke`: fast end-to-end validation on 1,000 documents.
- `dev`: local feedback on 10,000 documents.
- `seminar`: 10k, 100k, and 500k benchmark run with warmups and repeated measurements.
- `full`: larger repetition count for stronger medians.
- `ci`: lightweight automated health check.

## Output Structure

Each benchmark run writes a timestamped directory under `artifacts/runs/`:

```text
artifacts/
  runs/
    2026-06-17_153000_smoke/
      manifest.json
      raw_explain/
      metrics/
      charts/
      report/
      logs/
```

The important outputs are:

- `metrics/results.csv`: normalized raw benchmark rows.
- `metrics/summary_by_scenario.csv`: medians and scenario-level summaries.
- `raw_explain/...`: explain JSON for every measured query repetition.
- `report/summary.md`: generated seminar-oriented summary.
- `report/dashboard.html`: compact HTML report.

## Notes

- Visualization generation requires `pandas` and `matplotlib`.
- MongoDB operations require `pymongo` and a running MongoDB instance.
- Large seminar and full runs are intentionally expensive.
