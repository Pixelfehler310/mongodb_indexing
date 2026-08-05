# Frozen B/L/W1/W2 Benchmark Protocol

This document is the repository-local contract for the G3-approved experiment.
It supersedes scenario names, isolated-index comparisons, scales, and measurement
loops in the earlier concept documents.

## Dataset and scales

- Deterministic seed: `42`.
- Reference scales: 1,000, 10,000, and 100,000 products.
- `brand` is top-level and weighted; `Northstar` is common and `Summit` rare.
- `stock` supports the non-indexed-field update.
- The pilot records global tag/brand counts and full Q1/Q3 predicate counts.

## Read workload

| ID | Frozen query shape |
| --- | --- |
| Q1-eng | Electronics, active, price 100–150, price ascending, limit 24 |
| Q1-breit | Electronics, active, price 100–900, price ascending, limit 24 |
| Q2-häufig | outdoor tag, active, limit 24 |
| Q2-selten | limited tag, active, limit 24 |
| Q3-häufig | Northstar, Electronics, active, price ascending, limit 24 |
| Q3-selten | Summit, Electronics, active, price ascending, limit 24 |
| Q4 | exact existing productId, limit 1 |

## Complete index sets

Every set includes `_id_` and unique `{productId: 1}`.

- B: no further index.
- L: `{category: 1, isActive: 1, price: 1}`, `{tags: 1, isActive: 1}`,
  `{brand: 1, category: 1, isActive: 1, price: 1}`.
- W1: the L indexes for Q1 and Q2, with Q1 support reused for Q3.
- W2: partial `{category: 1, price: 1}` for active products plus `{tags: 1}`.

## Measurement contract

- Each set has its own deterministically seeded collection for reads.
- Three normal-query warmups precede 30 client-side latency repetitions.
- Repetitions interleave the four set collections using a deterministic cyclic
  rotation, so each set occupies every order position.
- `explain("executionStats")` is collected once per scenario/set pair and is not
  included in latency timing.
- W1 insert, W2a stock update, and W2b price update each use ten repetitions of
  100 products. Before every repetition the write collection is dropped,
  deterministically reseeded, and reindexed.
- Analysis reports median and IQR per scenario, structural Explain metrics,
  complete set storage, write effort, Pareto dominance, and priority-bound
  recommendations. It does not compute an overall score.

## Reproducibility contract

The manifest records MongoDB patch version, the declared image reference, the
runtime container image ID and repo digest, server startup parameters, Git state,
package versions, rotation schedule, seed summaries, and reset policy. The `full`
reference profile fails before measurement if the runtime digest cannot be
verified against the declared reference.
