# Visualization and Reporting

The visual layer should help the user understand the benchmark quickly and produce report-ready images. It should work from saved metrics so charts can be regenerated without rerunning MongoDB benchmarks.

## Output Goals

Each completed run should produce:

- `metrics/results.csv` for analysis in Python, Excel, or LibreOffice.
- `metrics/results.json` for reproducible programmatic access.
- `metrics/summary_by_scenario.csv` with aggregated medians.
- `charts/*.png` for paper-ready static figures.
- `report/summary.md` for quick written interpretation.
- `report/dashboard.html` for interactive inspection.

## Chart Set

### Chart 1: Execution Time by Scale

Purpose: show how latency changes as document count grows.

Recommended design:

- X-axis: document count or scale name.
- Y-axis: median execution time in milliseconds.
- Color: strategy.
- Facet or separate chart: scenario.
- Include points and lines.
- Use logarithmic Y-axis only if raw values differ too widely; note it clearly in the title or axis label.

Expected insight:

- Baseline grows more strongly with scale.
- Relevant indexes should flatten or reduce growth depending on selectivity.

### Chart 2: Documents Examined Ratio

Purpose: show scan efficiency independent of machine speed.

Computed metric:

```text
docs_examined_per_returned = totalDocsExamined / max(nReturned, 1)
```

Recommended design:

- Bar chart by scenario and strategy.
- Use median across repetitions.
- Highlight values close to 1 as efficient.

Expected insight:

- Strong index usage should examine close to the number of returned documents.
- Baseline scans should be much higher on broad collections.

### Chart 3: Keys Examined by Strategy

Purpose: show how much index work MongoDB performs.

Recommended design:

- Grouped bar chart by scenario and strategy.
- X-axis: scale.
- Y-axis: median keys examined.

Expected insight:

- Baseline should usually have zero keys examined.
- Indexed runs should show key traversal, which must be interpreted alongside docs examined.

### Chart 4: Sort Stage Heatmap

Purpose: make Scenario B easy to interpret.

Recommended design:

- Rows: strategy.
- Columns: scale.
- Cell value: percentage of measured repetitions with detected sort stage.
- Color: low is good, high is problematic.

Expected insight:

- Bad compound order should require an in-memory sort more often.
- ESR index should avoid the sort stage if the query plan follows expectations.

### Chart 5: Partial Index Evidence

Purpose: validate Scenario D and explain partial index behavior.

Recommended design:

- Bar chart comparing baseline and partial index for active product lookup.
- Include docs examined and keys examined.
- Optional secondary table for index size if collection stats are collected.

Expected insight:

- Query must include `isActive: true`.
- Partial index should be eligible and precise for active product lookup.

## Dashboard Layout

The dashboard should be practical and compact:

```text
Header
  Run id, profile, MongoDB version, seed, started/finished timestamps

Overview Cards
  Total measured rows
  Scales
  Scenarios
  Strategies
  Failed or missing rows

Charts
  Execution time by scale
  Documents examined ratio
  Keys examined by strategy
  Sort stage heatmap
  Partial index evidence

Tables
  Median metrics by scenario and strategy
  Raw metric rows with filters
  Artifact links or paths
```

Use an interactive HTML report for exploration and static PNG charts for seminar insertion.

## Markdown Summary Structure

`report/summary.md` should be generated with a stable structure:

```markdown
# Benchmark Summary: <run_id>

## Run Configuration

- Profile:
- MongoDB version:
- Random seed:
- Scales:
- Warmups:
- Repetitions:

## Key Observations

- Scenario A:
- Scenario B:
- Scenario C:
- Scenario D:

## Generated Charts

- charts/execution_time_by_scale.png
- charts/docs_examined_ratio.png
- charts/sort_stage_heatmap.png

## Notes for Seminar Write-Up

- Methodology notes:
- Anomalies:
- Interpretation cautions:
```

The first implementation can fill key observations with computed placeholders. Later, the user can edit the generated summary or copy findings into the seminar paper.

## Visual Style Requirements

The charts should be clean and optimized for interpretation:

- Clear titles with scenario names.
- Axis labels with units.
- Consistent strategy colors across all charts.
- No overloaded legends.
- Readable text at normal document size.
- Avoid decorative effects that distract from the data.
- Use color plus labels or patterns where practical so meaning is not color-only.

Suggested strategy color mapping:

```text
baseline_none: gray
single_category: blue
compound_bad_sort_first: orange
compound_esr: green
multikey_tags: purple
partial_product_active: teal
```

## Data Transformations

The visualization module should compute:

```text
median_execution_time_ms
min_execution_time_ms
max_execution_time_ms
median_total_docs_examined
median_total_keys_examined
median_n_returned
docs_examined_per_returned
sort_stage_rate
```

Optional if repetitions are high enough:

```text
p95_execution_time_ms
standard_deviation_execution_time_ms
coefficient_of_variation
```

## Visualization Tests

Use small fixture metrics to test chart generation.

Required checks:

- Every expected chart file exists.
- Every chart file is non-empty.
- Dashboard HTML exists and contains run id plus chart sections.
- Summary Markdown exists and includes profile, scale list, and scenario names.
- Visualization command fails clearly when metrics are missing.

Optional stronger checks:

- Validate PNG dimensions.
- Validate generated CSV summary columns.
- Validate no chart has an empty data frame.

## Report-Ready Interpretation Pattern

For each scenario, the generated summary should guide interpretation with the same structure:

```text
Scenario name
Question answered
Best observed strategy
Median execution time change
Documents examined change
Keys examined behavior
Sort-stage behavior if relevant
Caution or anomaly
```

This keeps the practical output aligned with the later written evaluation.