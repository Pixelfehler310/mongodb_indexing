# Project Concept

> Legacy design record. The frozen G3 protocol in
> [`08_frozen_protocol.md`](08_frozen_protocol.md) supersedes the scenario names,
> index candidates, scales, and measurement sequence below.

## Practical Goal

Build a runnable benchmark lab that empirically measures how selected MongoDB index strategies affect query behavior in an e-commerce product catalog. The project must generate synthetic products, apply controlled index configurations, execute realistic query scenarios, collect `explain("executionStats")` output, normalize metrics, and produce visual artifacts for interpretation.

The practical result should be a small command-line application, not only a notebook or theoretical write-up.

## Primary User

The primary user is a student or developer preparing empirical evidence for a MongoDB indexing seminar project. They need repeatable commands, predictable output folders, and charts that can be inspected quickly and reused in a written report.

## Core Use Cases

### Use Case 1: Verify the Environment

The user starts MongoDB through Docker and checks that the Python client can connect.

Expected command shape:

```powershell
docker compose up -d mongo
python -m mongodb_indexing_lab test-connection
```

Success means the command prints the MongoDB version, target database name, configured resource profile, and a clear pass/fail status.

### Use Case 2: Run a Fast Smoke Benchmark

The user validates that the complete pipeline works without waiting for the large dataset.

Expected command shape:

```powershell
python -m mongodb_indexing_lab benchmark --profile smoke
```

Success means a small dataset is generated, all scenarios execute, raw explain JSON is saved, normalized metrics are written, and charts are produced.

### Use Case 3: Run the Seminar Benchmark

The user runs the actual measurement sequence across the planned data scales: 10k, 100k, and 500k documents.

Expected command shape:

```powershell
python -m mongodb_indexing_lab benchmark --profile seminar
```

Success means the run is reproducible, timestamped, and documented by a manifest that captures configuration, dataset sizes, scenario list, index list, MongoDB version, random seed, repetitions, and output paths.

### Use Case 4: Regenerate Visualizations

The user adjusts chart styling or reruns report generation from existing metrics without repeating the expensive benchmark.

Expected command shape:

```powershell
python -m mongodb_indexing_lab visualize --run-id 2026-06-17_1530_seminar
```

Success means charts and report files are rebuilt from normalized metrics and the manifest.

### Use Case 5: Inspect Query Behavior

The user wants to inspect one scenario and one index strategy in detail.

Expected command shape:

```powershell
python -m mongodb_indexing_lab explain --scale small --scenario shop_filter_sort --strategy compound_esr
```

Success means the command prints the winning plan summary, execution metrics, and raw explain artifact path.

## Scope

The project includes:

- Dockerized MongoDB Community Edition.
- Python CLI using `pymongo`.
- Deterministic synthetic product generation.
- Dataset scales for small, medium, and large benchmark runs.
- Index strategy management.
- Query scenario execution.
- Explain-output parsing.
- Metrics normalization.
- Static and interactive visualizations.
- Test-driven implementation.

The project excludes:

- Comparison against relational databases.
- Production web application behavior.
- Multi-node MongoDB cluster benchmarking.
- The final seminar paper text itself.
- Automated source citation management for the written work.

## Important Corrections and Clarifications

### Baseline Plus Four Index Types

The rough specification says "exactly four index configurations" but lists baseline plus four concrete index types. The implementation should model this as:

- Baseline control: no custom index.
- Single field index.
- Compound index.
- Multikey index.
- Partial index.

Scenario B also needs an intentionally bad compound index as a control run. This should be treated as a scenario-specific comparison strategy, not as an additional headline index type.

### ESR Index Ordering

The rough specification proposes `{"category": 1, "price": 1, "isActive": 1}` as the ESR compound index. For the query `category == "Electronics"`, `isActive == true`, sorted by `price desc`, the stronger practical ESR candidate is:

```json
{ "category": 1, "isActive": 1, "price": -1 }
```

Equality predicates should come first, then the sort field. The implementation plan should include this corrected index as `compound_esr` and may keep the originally proposed order as a documented comparison if useful.

### Missing Partial Index Scenario

The rough specification defines a partial index but does not define a scenario that validates it. Add Scenario D:

```javascript
db.products.find({ productId: selectedActiveProductId, isActive: true })
```

with partial index:

```javascript
db.products.createIndex(
  { productId: 1 },
  { partialFilterExpression: { isActive: true }, name: "idx_productId_active_only" }
)
```

The query must include `isActive: true` so MongoDB is allowed to use the partial index.

## Success Criteria

The project is successful when:

- A new developer can run the smoke profile with only Python, Docker, and the repository instructions.
- The benchmark runner can execute all required scenarios across small, medium, and large scales.
- Every run stores raw explain JSON and normalized metrics.
- Charts show the effect of data growth and index selection clearly.
- Tests protect data generation, index definitions, query definitions, explain parsing, artifact writing, and visualization generation.
- The final artifacts are useful for a practical empirical chapter in a seminar paper.
