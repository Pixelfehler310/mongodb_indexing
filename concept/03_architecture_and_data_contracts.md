# Architecture and Data Contracts

> Legacy architecture snapshot. The current data, scenario, index-set, and
> measurement contracts are in [`08_frozen_protocol.md`](08_frozen_protocol.md).

## Planned Repository Structure

```text
mongodb_indexing/
  README.md
  pyproject.toml
  docker-compose.yml
  .env.example
  scripts/
    run.ps1
    run.sh
  src/
    mongodb_indexing_lab/
      __init__.py
      __main__.py
      cli.py
      config.py
      db/
        __init__.py
        client.py
        reset.py
      data/
        __init__.py
        factory.py
        seed.py
        distributions.py
      indexes/
        __init__.py
        registry.py
        manager.py
      scenarios/
        __init__.py
        registry.py
        queries.py
      benchmark/
        __init__.py
        profiles.py
        runner.py
        explain.py
        metrics.py
        artifacts.py
      visualize/
        __init__.py
        charts.py
        dashboard.py
        summary.py
  tests/
    unit/
    integration/
    e2e/
    fixtures/
      explain/
  artifacts/
    runs/
```

## Runtime Components

### CLI Layer

The CLI should be the main user interface. A simple `argparse` implementation is enough, but `Typer` can improve command help and validation if the dependency is acceptable.

Planned commands:

```text
test-connection
seed --scale <scale> --reset
indexes list
indexes apply --strategy <strategy>
explain --scale <scale> --scenario <scenario> --strategy <strategy>
benchmark --profile <profile>
visualize --latest
visualize --run-id <run_id>
```

### Configuration Layer

Configuration should be explicit and serializable into the run manifest.

Important fields:

```text
mongo_uri
database_name
collection_name
random_seed
insert_batch_size
artifact_root
default_profile
mongo_connect_timeout_ms
mongo_server_selection_timeout_ms
```

Sources, in priority order:

1. CLI arguments.
2. Environment variables.
3. `.env` file if loaded by the project.
4. Code defaults.

### Database Layer

The database layer should stay small and predictable:

- Create a `MongoClient` with explicit timeouts.
- Resolve database and collection names from config.
- Provide `ping`, `server_info`, `drop_benchmark_database`, and `collection_stats` helpers.
- Avoid global clients in import-time code.

### Data Generation Layer

The data layer owns synthetic products and distributions. It must not know about benchmark scenarios or visualizations.

Recommended category set:

```text
Sports
Electronics
Fashion
Home
Books
Beauty
Toys
Automotive
```

Recommended tag pool:

```text
outdoor
premium
sale
new
eco
wireless
lightweight
durable
popular
limited
```

The tags `outdoor` and `limited` form the Scenario C selectivity comparison. Their observed prevalence is recorded after seeding, and `outdoor` must occur at least twice as often as `limited`.

### Index Layer

The index layer owns strategy definitions and creation behavior. It should expose data objects such as:

```text
IndexStrategy
  name
  description
  indexes_to_create
  expected_use_cases
```

The manager should always drop custom indexes before applying a strategy, except when explicitly asked to preserve them for debugging.

### Scenario Layer

The scenario layer owns query shapes. It should not create indexes or write artifacts.

Recommended data object:

```text
QueryScenario
  name
  description
  filter
  sort
  limit
  projection
  parameter_resolver
  compatible_strategies
```

Scenario D receives one active `productId` resolved during seeding. The same value is reused across all strategies and repetitions so parameter lookup cannot warm or bias one comparison.

### Benchmark Layer

The benchmark layer orchestrates scales, strategies, scenarios, repetitions, warmups, index switching, explain execution, and artifact writing.

It should be deterministic and verbose enough that a failed run can be diagnosed from logs and the manifest.

### Visualization Layer

The visualization layer must work from saved metrics only. It should not require MongoDB to be running.

## Product Document Contract

The collection name should be `products`.

Required fields:

| Field | Type | Generation Rule |
| --- | --- | --- |
| `_id` | ObjectId | Created by MongoDB |
| `productId` | string | UUIDv4 string |
| `title` | string | Human-readable synthetic title |
| `category` | string | One value from category set |
| `price` | double | 5.00 to 999.00 |
| `tags` | string array | 1 to 5 tags from tag pool |
| `isActive` | boolean | Approximately 80 percent true, 20 percent false |
| `specifications.brand` | string | One value from brand set |
| `specifications.weight` | double | Positive decimal value |
| `createdAt` | datetime | Deterministic date range based on seed |

Validation should happen in tests and optional runtime sanity checks. MongoDB schema validation is optional; it may add noise to insertion performance and is not required for the index benchmark.

## Scale Contract

| Scale | Documents | Purpose |
| --- | ---: | --- |
| `tiny` | 1,000 | Fast local development and CI smoke |
| `small` | 10,000 | Required seminar scale S |
| `medium` | 100,000 | Required seminar scale M |
| `large` | 500,000 | Required seminar scale L |

The rough specification only requires small, medium, and large. The extra `tiny` scale is for fast testing and should not be used as seminar evidence.

## Index Strategy Contract

| Strategy | Definition | Purpose |
| --- | --- | --- |
| `baseline_none` | No custom index | Measure collection scan behavior |
| `single_category` | `{ category: 1 }` | Optimize category filter |
| `compound_bad_sort_first` | `{ price: -1, category: 1, isActive: 1 }` | Demonstrate poor order for Scenario B |
| `compound_esr` | `{ category: 1, isActive: 1, price: -1 }` | Validate ESR behavior for equality plus sort |
| `multikey_tags` | `{ tags: 1 }` | Validate array index behavior |
| `full_product_id` | `{ productId: 1 }` | Full-index control for the partial-index comparison |
| `partial_product_active` | `{ productId: 1 }` with `{ isActive: true }` partial filter | Validate active product lookup and partial index eligibility |

## Scenario Contract

| Scenario | Filter | Sort | Expected Main Signal |
| --- | --- | --- | --- |
| `standard_category_filter` | `{ category: "Sports" }` | none | Single index reduces docs examined |
| `shop_filter_sort` | `{ category: "Electronics", isActive: true }` | `{ price: -1 }` | ESR index reduces docs examined and avoids sort stage |
| `tag_search` | `{ tags: "outdoor" }` | none | Multikey index uses array index entries |
| `tag_search_selective` | `{ tags: "limited" }` | none | Compare multikey benefit at higher selectivity |
| `active_product_lookup` | `{ productId: <active id>, isActive: true }` | none | Partial index is eligible and precise |

## Explain Metrics Contract

The parser should extract:

```text
executionTimeMillis
totalDocsExamined
totalKeysExamined
nReturned
hasSortStage
winningStageSummary
indexNameUsed
```

The parser should tolerate MongoDB version differences. Query plans can be nested differently depending on engine and version. Use recursive traversal of explain output rather than assuming one fixed path.

## Artifact Contract

Each run should create:

```text
manifest.json
raw_explain/<scale>/<scenario>/<strategy>/rep_<n>.json
metrics/results.csv
metrics/results.json
metrics/summary_by_scenario.csv
metrics/index_observations.csv
analysis/hypothesis_assessment.json
charts/*.png
charts/*.svg
report/summary.md
report/dashboard.html
logs/run.log
```

The manifest should include:

```text
run_id
profile
started_at
finished_at
status
mongo_version
python_version
package_version
git_commit_if_available
config
scales
scenarios
strategies
warmups
repetitions
artifact_paths
```

## Dependency Candidates

Core dependencies:

- `pymongo` for MongoDB access.
- `python-dotenv` if `.env` support is wanted.
- `typer` or standard `argparse` for CLI.

Development dependencies:

- `pytest`.
- `pytest-cov`.
- `ruff` for linting and formatting.

Visualization dependencies:

- `pandas` for tabular metrics.
- `plotly` for interactive HTML charts.
- `kaleido` for static image export from Plotly, or `matplotlib` as a simpler static-only alternative.

The implementation should keep dependencies modest, but the visualization output should be polished enough for quick interpretation.
