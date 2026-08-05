# TDD and Quality Strategy

The current experiment contract is [`08_frozen_protocol.md`](08_frozen_protocol.md).
Where older examples below use isolated strategy names, the frozen B/L/W1/W2
matrix takes precedence.

## Testing Philosophy

The benchmark measures database behavior, so tests should protect correctness and reproducibility without pretending that timing is perfectly stable. Test exact code behavior where possible and use tolerant assertions for benchmark outcomes.

Stable assertions:

- Generated document shape and value ranges.
- Determinism with a fixed random seed.
- Index definitions and names.
- Query filter and sort definitions.
- Explain parser output from fixtures.
- Artifact paths and file formats.
- Visualization files are generated and non-empty.

Careful assertions:

- Normal-query client latency comparisons.
- Exact query planner shape across MongoDB versions.
- Absolute performance thresholds.

## Test Layers

### Unit Tests

Run without Docker or MongoDB.

Target modules:

- `config.py`
- `data/factory.py`
- `data/distributions.py`
- `indexes/registry.py`
- `scenarios/queries.py`
- `benchmark/explain.py`
- `benchmark/metrics.py`
- `benchmark/artifacts.py`
- `visualize/charts.py` using fixture metrics

Example test names:

```text
test_product_factory_creates_required_fields
test_product_factory_is_deterministic_for_seed
test_index_registry_contains_expected_strategy_names
test_compound_esr_index_uses_equality_fields_before_sort
test_standard_category_filter_query_shape
test_explain_parser_extracts_execution_stats_from_fixture
test_sort_stage_detector_finds_nested_sort_stage
test_results_csv_roundtrip
test_chart_generator_writes_non_empty_png
```

### Integration Tests

Require a running MongoDB container. Mark them separately so normal unit runs stay fast.

Target behaviors:

- Connect and ping MongoDB.
- Reset benchmark database.
- Seed tiny dataset.
- Apply each index strategy and verify `list_indexes()` output.
- Run each Q1–Q4 variant once for every full set and save one raw explain
  output per scenario/set pair.
- Confirm the W2 partial index is used only for query shapes that imply
  `isActive: true`.

Suggested marker:

```python
@pytest.mark.integration
```

Suggested command:

```powershell
pytest tests/integration -m integration --run-mongo
```

### End-to-End Tests

Run the full smoke pipeline with a tiny dataset.

Target behaviors:

- `benchmark --profile smoke` completes.
- Manifest exists and status is successful.
- `results.csv` contains rows for all required scenarios.
- One raw explain file exists for every scenario/set pair. Explain is deliberately
  separate from the normal-query latency repetitions and is referenced by every
  associated latency row.
- `visualize --latest` creates charts and dashboard.

Suggested command:

```powershell
pytest tests/e2e
```

## Test-First Workflow by Feature

### Feature: Product Factory

1. Write tests for required fields, ranges, tag count, and deterministic seed.
2. Implement factory with plain Python random generator passed as dependency.
3. Add distribution test for active ratio using a larger generated sample.
4. Refactor into batch generator only after single-product tests pass.

### Feature: Index Registry

1. Write tests that assert strategy names and index documents.
2. Implement immutable registry objects.
3. Add integration tests for actual MongoDB index creation.
4. Add manager logic for drop-and-apply behavior.

### Feature: Query Scenarios

1. Write tests for each scenario filter and sort.
2. Implement scenario registry.
3. Add parameter resolver tests for active product lookup.
4. Add integration test that each scenario can run against tiny seeded data.

### Feature: Explain Parser

1. Add tiny explain JSON fixtures for baseline, IXSCAN, and SORT-stage plans.
2. Write parser tests against fixtures.
3. Implement recursive traversal for stage and index detection.
4. Add integration test to compare parser output with live explain output.

### Feature: Benchmark Runner

1. Write unit tests for profile expansion.
2. Write unit tests for artifact path creation using temporary directories.
3. Implement orchestration with one scale and one scenario first.
4. Extend to all profile combinations after tests pass.
5. Add e2e smoke test.

### Feature: Visualization

1. Create fixture `results.csv` with a few representative rows.
2. Write tests that chart functions create expected files.
3. Implement charts from fixture metrics before using live benchmark output.
4. Add dashboard and markdown summary generation.

## Benchmark-Specific Quality Rules

### Avoid Flaky Time Assertions

Do not fail tests because measured client latency is slightly higher than expected. Use timing in reports, not as a strict test gate.

Good test assertion:

```text
single_category totalDocsExamined is lower than baseline for a controlled tiny dataset
```

Risky test assertion:

```text
set L client latency must be less than 5 ms
```

### Prefer Structural Explain Assertions

For index behavior, assert structural signals:

- `totalKeysExamined > 0` for index-backed scenarios.
- `totalDocsExamined` lower than baseline where selectivity allows it.
- Winning plan summary contains `IXSCAN` where expected.
- Q1 with L/W1/W2 has no detected `SORT` stage if MongoDB chooses the expected plan.

### Keep Integration Datasets Tiny

Integration tests should seed around 100 to 1,000 documents. Large empirical runs belong to benchmark profiles, not the normal test suite.

### Fixture Golden Files

Keep small explain JSON fixtures under `tests/fixtures/explain/`. They should be edited intentionally and reviewed when MongoDB versions change.

Recommended fixtures:

```text
collscan_category_filter.json
ixscan_category_filter.json
compound_esr_no_sort.json
compound_bad_with_sort.json
multikey_tag_search.json
partial_active_lookup.json
```

## Continuous Validation Commands

Fast local loop:

```powershell
pytest tests/unit
```

Full local validation:

```powershell
docker compose up -d mongo
pytest --run-mongo
python -m mongodb_indexing_lab benchmark --profile smoke
python -m mongodb_indexing_lab visualize --latest
```

Before a seminar measurement run:

```powershell
pytest --run-mongo
python -m mongodb_indexing_lab benchmark --profile smoke
python -m mongodb_indexing_lab benchmark --profile seminar
python -m mongodb_indexing_lab visualize --latest
```

## Coverage Targets

Coverage should be useful, not decorative.

Suggested targets:

- At least 85 percent line coverage for pure Python modules.
- All index definitions covered by direct tests.
- All scenario definitions covered by direct tests.
- Explain parser covered by multiple fixture shapes.
- One e2e smoke test covering the full command path.

## Manual Review Checklist for Benchmark Credibility

After smoke and seminar runs, inspect:

- Does the manifest match the intended profile?
- Are all expected scales present?
- Are all expected scenarios present?
- Is one separate raw explain file present per scenario/set pair and linked by
  every associated latency row?
- Does baseline examine many more documents than indexed strategies where expected?
- Do Q1–Q3 show the intended structural differences between B/L/W1/W2?
- Does Q4 use the shared unique `productId` index in every set?
- Are chart labels readable and units clear?
