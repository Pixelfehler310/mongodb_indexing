# Benchmark Run Profiles

> Legacy profile design. Current scales, repetition counts, rotation, and reset
> rules are defined by [`08_frozen_protocol.md`](08_frozen_protocol.md).

The project should support several run profiles so the user can choose the right amount of work for the moment. The same benchmark engine should power all profiles; only scale, repetitions, and output settings change.

## Profile Overview

| Profile | Purpose | Dataset Sizes | Repetitions | Expected Use |
| --- | --- | ---: | ---: | --- |
| `smoke` | Verify the whole pipeline quickly | 1,000 | 1 | First run, e2e test, demos |
| `dev` | Compare behavior while coding | 10,000 | 3 | Local implementation feedback |
| `seminar` | Produce required empirical evidence | 10k, 100k, 500k | 5 measured plus warmups | Main practical results |
| `full` | More robust final run | 10k, 100k, 500k | 10 or more measured plus warmups | Optional final confidence |
| `ci` | Automated health check | 500 to 1,000 | 1 | Continuous validation |

## Profile Details

### Smoke Profile

Goal: prove the full path works.

Recommended settings:

```yaml
name: smoke
scales:
  tiny: 1000
warmups: 0
repetitions: 1
reset_database: true
generate_charts: true
include_raw_explain: true
```

Command:

```powershell
python -m mongodb_indexing_lab benchmark --profile smoke
```

Expected output:

- One timestamped artifact folder.
- Raw explain JSON for each required scenario and strategy comparison.
- `results.csv` and `results.json`.
- Static charts and dashboard.

### Development Profile

Goal: provide enough data to observe trends while staying fast.

Recommended settings:

```yaml
name: dev
scales:
  small: 10000
warmups: 1
repetitions: 3
reset_database: true
generate_charts: true
include_raw_explain: true
```

Command:

```powershell
python -m mongodb_indexing_lab benchmark --profile dev
```

Use this profile when changing scenario logic, chart generation, or index definitions.

### Seminar Profile

Goal: generate the required evidence for the practical project.

Recommended settings:

```yaml
name: seminar
scales:
  small: 10000
  medium: 100000
  large: 500000
warmups: 2
repetitions: 5
reset_database: true
generate_charts: true
include_raw_explain: true
clear_plan_cache_between_strategies: true
```

Command:

```powershell
python -m mongodb_indexing_lab benchmark --profile seminar
```

This profile should be treated as the main empirical run. Avoid running other heavy applications during this run.

### Full Profile

Goal: produce a more stable final dataset if time allows.

Recommended settings:

```yaml
name: full
scales:
  small: 10000
  medium: 100000
  large: 500000
warmups: 3
repetitions: 10
reset_database: true
generate_charts: true
include_raw_explain: true
clear_plan_cache_between_strategies: true
collect_collection_stats: true
```

Command:

```powershell
python -m mongodb_indexing_lab benchmark --profile full
```

This profile is optional. It costs more time but gives better medians and exposes outliers.

### CI Profile

Goal: catch broken commands, parser logic, and artifact generation.

Recommended settings:

```yaml
name: ci
scales:
  tiny: 500
warmups: 0
repetitions: 1
reset_database: true
generate_charts: false
include_raw_explain: true
```

Command:

```powershell
python -m mongodb_indexing_lab benchmark --profile ci
```

CI should not assert performance speed. It should assert completion and artifact correctness.

## Scenario and Strategy Pairing

Not every scenario needs every strategy. Running only meaningful pairs keeps output easy to interpret.

| Scenario | Strategies to Run |
| --- | --- |
| `standard_category_filter` | `baseline_none`, `single_category` |
| `shop_filter_sort` | `baseline_none`, `compound_bad_sort_first`, `compound_esr` |
| `tag_search` | `baseline_none`, `multikey_tags` |
| `tag_search_selective` | `baseline_none`, `multikey_tags` |
| `active_product_lookup` | `baseline_none`, `full_product_id`, `partial_product_active` |

Optional expanded mode can run every scenario against every strategy for exploration, but the default seminar run should stay focused on the comparisons that answer the use cases.

## Benchmark Orchestration Flow

For each scale:

1. Reset benchmark database.
2. Generate deterministic dataset using the configured seed.
3. Insert documents in batches.
4. Record dataset distribution summary.
5. For each scenario-strategy pair:
   - Drop custom indexes.
   - Apply selected strategy.
   - Optionally clear plan cache.
   - Run warmup explains if configured.
   - Run measured explain repetitions.
   - Save raw explain JSON.
   - Parse and append normalized metrics.
6. Write scale-level summary.
7. Continue to next scale.
8. Write final manifest and optional charts.

## Use-Case Optimized Command Set

### First-Time User

```powershell
.\scripts\run.ps1 setup
.\scripts\run.ps1 mongo-up
.\scripts\run.ps1 smoke
```

### Developer Inner Loop

```powershell
.\scripts\run.ps1 test
.\scripts\run.ps1 benchmark smoke
```

### Measurement Day

```powershell
.\scripts\run.ps1 test
.\scripts\run.ps1 benchmark seminar
.\scripts\run.ps1 visualize latest
```

### Rebuild Charts Only

```powershell
.\scripts\run.ps1 visualize latest
```

### Inspect One Query

```powershell
python -m mongodb_indexing_lab explain --scale small --scenario shop_filter_sort --strategy compound_esr
```

## Runtime Feedback Requirements

The CLI should print progress in a compact, useful format:

```text
Run: 2026-06-17_1530_seminar
Scale: medium (100000 documents)
Seed: 42
Scenario: shop_filter_sort
Strategy: compound_esr
Repetition: 3/5
Docs examined: 12637
Keys examined: 12637
Returned: 12637
Sort stage: false
Raw explain: artifacts/runs/.../rep_3.json
```

Long runs should make it obvious where time is being spent: seeding, index creation, query execution, parsing, or chart generation.

## Reproducibility Controls

- Fixed random seed in every manifest.
- MongoDB version recorded.
- Python version recorded.
- Dependency versions recorded if practical.
- Docker resource settings recorded.
- Scale sizes recorded.
- Warmup and repetition counts recorded.
- Scenario and strategy registry version recorded by package version or git commit.

## Benchmark Hygiene

Recommended practices for the seminar and full profiles:

- Close unrelated heavy applications.
- Run on AC power if using a laptop.
- Use Docker resource limits if the host allows it.
- Avoid interpreting one repetition as truth.
- Prefer medians over single timing values.
- Use `totalDocsExamined`, `totalKeysExamined`, and sort-stage presence as the strongest evidence.
