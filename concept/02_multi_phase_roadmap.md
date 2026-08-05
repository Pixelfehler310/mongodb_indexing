# Multi-Phase Roadmap

> Legacy roadmap. The implemented G3 experiment is defined by
> [`08_frozen_protocol.md`](08_frozen_protocol.md).

This roadmap is designed for test-driven implementation. Each phase contains concrete deliverables, suggested tests, and an exit gate.

## Phase 0: Repository Scaffold and Developer Experience

### Objective

Create the base project structure and make the future project easy to run on Windows and other platforms.

### Deliverables

- `pyproject.toml` with package metadata and dependencies.
- `src/mongodb_indexing_lab/` package.
- `tests/` structure split into unit, integration, and end-to-end tests.
- `docker-compose.yml` with a single MongoDB service.
- `.env.example` with database and benchmark defaults.
- `scripts/run.ps1` and optional `scripts/run.sh` wrappers.
- `README.md` with quick start commands.

### TDD Starting Tests

- CLI imports without side effects.
- `python -m mongodb_indexing_lab --help` exits successfully.
- Configuration loads defaults from code and overrides from environment variables.
- Missing or invalid configuration produces useful errors.

### Exit Gate

The command below should run without touching MongoDB:

```powershell
pytest tests/unit
python -m mongodb_indexing_lab --help
```

## Phase 1: MongoDB Infrastructure and Connection Layer

### Objective

Provide a reproducible local MongoDB runtime with predictable connection handling.

### Deliverables

- Docker Compose MongoDB service with healthcheck.
- Optional CPU and memory limits documented in compose or an override file.
- Python connection module that creates a `MongoClient` with timeouts.
- `test-connection` CLI command.
- Database reset utility for benchmark runs.

### Suggested Docker Service Features

- Named container such as `mongodb-indexing-lab`.
- Published port `27017` by default.
- Volume for local MongoDB data during development.
- Separate clean-run option that drops the benchmark database.
- Healthcheck using `mongosh` or equivalent command.

### TDD and Integration Tests

- Unit test that connection settings construct the expected URI.
- Integration test that pings MongoDB when the container is running.
- Integration test that reset removes only the configured benchmark database.

### Exit Gate

The command below reports MongoDB availability and version:

```powershell
python -m mongodb_indexing_lab test-connection
```

## Phase 2: Deterministic Product Data Generation

### Objective

Generate realistic product documents at configurable scales with deterministic random seeds.

### Deliverables

- Product factory for one document.
- Batch generator for streaming documents.
- Seeder that bulk-inserts in configurable batch sizes.
- Scale presets: `tiny`, `small`, `medium`, `large`.
- Distribution summary after seeding.

### Data Contract

Each document should match the rough specification:

```json
{
  "productId": "uuid-v4-string",
  "title": "string",
  "category": "Sports | Electronics | Fashion | ...",
  "price": 5.0,
  "tags": ["outdoor"],
  "isActive": true,
  "specifications": {
    "brand": "string",
    "weight": 1.25
  },
  "createdAt": "datetime"
}
```

### TDD Tests

- Product factory returns all required fields with valid types.
- `productId` values are unique within generated batches.
- Price is within the configured range.
- Tags contain 1 to 5 entries.
- `isActive` distribution is approximately 80/20 for sufficiently large generated sets.
- Same seed produces the same generated product sequence.
- Seeder inserts the expected document count.

### Exit Gate

The command below seeds a small dataset and prints a distribution summary:

```powershell
python -m mongodb_indexing_lab seed --scale small --reset
```

## Phase 3: Index Strategy Manager

### Objective

Create, drop, and verify all benchmark index configurations in a controlled way.

### Deliverables

- Strategy registry for index definitions.
- Baseline strategy that drops all custom indexes.
- Single field index strategy.
- Compound ESR strategy.
- Bad compound strategy for Scenario B comparison.
- Multikey index strategy.
- Partial index strategy.
- Index verification command.

### Index Definitions

Planned names and definitions:

```text
baseline_none:
  no custom index, only _id

single_category:
  { category: 1 }

compound_bad_sort_first:
  { price: -1, category: 1, isActive: 1 }

compound_esr:
  { category: 1, isActive: 1, price: -1 }

multikey_tags:
  { tags: 1 }

partial_product_active:
  { productId: 1 }, partialFilterExpression: { isActive: true }

full_product_id:
  { productId: 1 }
```

### TDD Tests

- Unit test the registry returns stable index specs and names.
- Unit test baseline strategy does not attempt to drop `_id_`.
- Integration test each strategy creates exactly the expected custom indexes.
- Integration test switching strategies drops previous custom indexes before creating new ones.
- Integration test partial index contains the expected `partialFilterExpression`.

### Exit Gate

The command below applies and verifies an index strategy:

```powershell
python -m mongodb_indexing_lab indexes apply --strategy compound_esr
python -m mongodb_indexing_lab indexes list
```

## Phase 4: Query Scenario Executor

### Objective

Implement realistic query scenarios and capture `explain("executionStats")` output for each strategy and scale.

### Deliverables

- Scenario registry.
- Query builder functions.
- Explain executor.
- Winning-plan summarizer.
- Sort-stage detector.
- Raw explain JSON writer.

### Scenario Matrix

| Scenario | Use Case | Query Shape | Primary Comparison |
| --- | --- | --- | --- |
| A | Standard category filter | `{ category: "Sports" }` | baseline vs `single_category` |
| B | Shop filter and sort | `{ category: "Electronics", isActive: true }`, sort `price desc` | baseline vs bad compound vs `compound_esr` |
| C | Tag search | `{ tags: "outdoor" }` | baseline vs `multikey_tags` |
| C2 | Selective tag search | `{ tags: "limited" }` | baseline vs `multikey_tags` |
| D | Active product lookup | `{ productId: selectedActiveProductId, isActive: true }` | baseline vs full vs partial `productId` index |

### TDD Tests

- Unit test each scenario builds the expected query and sort document.
- Unit test Scenario D only selects active product IDs.
- Unit test invalid scenario or strategy names fail clearly.
- Explain parser extracts `executionTimeMillis`, `totalDocsExamined`, `totalKeysExamined`, and returned count from fixture JSON.
- Sort detector identifies nested `SORT` stages in classic and SBE-style explain outputs where possible.

### Exit Gate

One scenario can be executed against a tiny seeded database and produces a raw explain artifact:

```powershell
python -m mongodb_indexing_lab explain --scale tiny --scenario standard_category_filter --strategy single_category
```

## Phase 5: Benchmark Runner and Metrics Normalization

### Objective

Run controlled benchmark profiles and convert raw explain output into comparable tabular metrics.

### Deliverables

- Run profile registry.
- Benchmark orchestrator.
- Warmup and measured repetition support.
- Optional plan cache clear between strategy changes.
- Artifact manifest.
- Normalized `results.csv` and `results.json`.

### Metrics Contract

Each measured row should include:

```text
run_id
profile
scale_name
document_count
scenario
strategy
repetition
random_seed
execution_time_ms
total_docs_examined
total_keys_examined
n_returned
has_sort_stage
winning_stage_summary
index_name_used
raw_explain_path
created_at
```

### TDD Tests

- Unit test profile expansion produces the expected scale, scenario, and strategy combinations.
- Unit test metrics rows serialize to CSV and JSON.
- Unit test median and aggregate summaries are computed correctly from fake rows.
- Integration smoke benchmark produces a manifest and at least one metric row per required scenario.

### Exit Gate

Smoke benchmark completes and writes a complete artifact folder:

```powershell
python -m mongodb_indexing_lab benchmark --profile smoke
```

## Phase 6: Visualization and Report Generation

### Objective

Generate clear visual outputs optimized for the seminar use case and for quick development inspection.

### Deliverables

- Chart generation module.
- Markdown summary generator.
- Interactive HTML dashboard.
- Static image export for report usage.
- Visual validation tests.

### Required Charts

- Execution time vs data scale by scenario and strategy.
- Documents examined vs returned documents ratio.
- Keys examined by strategy.
- In-memory sort heatmap for Scenario B.
- Optional index size comparison for partial index analysis.

### TDD Tests

- Chart generator accepts a tiny fixture CSV and writes non-empty image files.
- Dashboard generator writes an HTML file containing the expected chart sections.
- Markdown summary includes profile, run id, scale list, and key findings placeholders.
- Visualization command can regenerate charts from existing metrics without MongoDB.

### Exit Gate

Visualization can be regenerated from the latest smoke run:

```powershell
python -m mongodb_indexing_lab visualize --latest
```

## Phase 7: Full Seminar Run and Evidence Review

### Objective

Run the empirical benchmark profile and review whether outputs are credible and paper-ready.

### Deliverables

- `seminar` benchmark profile covering 10k, 100k, and 500k documents.
- Full artifact folder.
- Summary table of medians per scenario and scale.
- Charts exported as PNG and optional SVG.
- Notes file for observed behavior and anomalies.

### Quality Checks

- Confirm baseline scenarios show `COLLSCAN` or equivalent full scan behavior.
- Confirm indexed scenarios show `IXSCAN` or index usage where expected.
- Confirm `compound_esr` avoids in-memory sort for Scenario B if the plan allows it.
- Confirm Scenario D includes `isActive: true` so partial index usage is valid.
- Confirm metrics look plausible across document scales.

### Exit Gate

The seminar profile completes and the generated summary identifies the best index strategy per scenario.

```powershell
python -m mongodb_indexing_lab benchmark --profile seminar
python -m mongodb_indexing_lab visualize --latest
```

## Phase 8: Polish, Documentation, and Handoff

### Objective

Make the project pleasant to reuse and resilient enough for final seminar work.

### Deliverables

- Final quick start in root `README.md`.
- Troubleshooting section for Docker, ports, memory limits, and slow runs.
- Example smoke artifact committed only if it is tiny and useful.
- `.gitignore` entries for large generated artifacts.
- Final acceptance checklist completed.

### Final Test Gate

```powershell
pytest
python -m mongodb_indexing_lab benchmark --profile smoke
python -m mongodb_indexing_lab visualize --latest
```
