# Results Interpretation

This file explains the benchmark results from the seminar run in simple language. It does not only repeat the numbers. It also explains what the numbers mean and why they matter from a database theory point of view.

The benchmark compares MongoDB query behavior with different index strategies on a synthetic e-commerce product catalog. The measured dataset sizes are:

- small: 10,000 documents
- medium: 100,000 documents
- large: 500,000 documents

The benchmark is based on MongoDB `explain("executionStats")` output. That means the analysis is grounded in what the query planner and execution engine actually did.

## What The Main Metrics Mean

Before looking at the scenarios, it helps to understand the measured values.

### Execution Time

`executionTimeMillis` is the runtime of the query in milliseconds.

This is useful, but it is not the strongest scientific signal on its own. Runtime can change because of CPU scheduling, caching, Docker overhead, and other system effects. So the timing values matter, but they should be read together with the structural metrics below.

### Documents Examined

`totalDocsExamined` tells us how many real documents MongoDB had to inspect.

This is one of the most important values in the whole project. A good index should reduce the number of touched documents. In the ideal case, the number of examined documents is the same as the number of returned documents.

### Keys Examined

`totalKeysExamined` tells us how many index entries MongoDB traversed.

This shows whether an index is being used and how much work the index still creates. An index is not automatically good just because it exists. A badly ordered index can still force MongoDB to walk a very large part of the index.

### Sort Stage

`hasSortStage` shows whether MongoDB needed an in-memory sort.

From theory, this matters because sorting in memory is extra work. If an index already stores the data in the needed order, MongoDB can avoid that additional sort step.

## Theoretical Basis

The results are easiest to understand if we connect them to a few basic ideas.

### B-Tree Principle

MongoDB indexes are based on B-tree-like structures. That means MongoDB can use an ordered structure to find matching values faster than scanning the whole collection.

Without a useful index, MongoDB usually falls back to `COLLSCAN`, which means it reads the collection from beginning to end.

### Selectivity

An index helps most when the filter condition is selective, which means it narrows the result set down strongly.

If half of the collection matches the query, the index may still work correctly, but it may not reduce runtime very much. This is important for Scenario C.

### ESR Rule

For compound indexes, the field order matters.

The ESR idea means:

- Equality fields first
- Sort field next
- Range field later

For Scenario B, the correct practical order is:

`{ category: 1, isActive: 1, price: -1 }`

This is why the `compound_esr` strategy should outperform the badly ordered comparison index.

### Multikey Indexes

Array fields like `tags` need a multikey index. MongoDB stores separate index entries for array values, so the engine can search for one tag without scanning every document.

But again, this only creates a strong speedup if the tag is selective enough.

### Partial Indexes

A partial index only contains documents that match a filter, here `isActive: true`.

This helps when the query itself contains the same condition. In that case MongoDB can use a smaller, more precise index instead of looking at the whole collection.

## Scenario A: Standard Category Filter

Query:

`{ category: "Sports" }`

Comparison:

- `baseline_none`
- `single_category`

### Measured Results

Small scale:

- baseline: 2 ms, 10,000 docs examined, 0 keys examined, 1,861 results
- single index: 1 ms, 1,861 docs examined, 1,861 keys examined, 1,861 results

Medium scale:

- baseline: 23 ms, 100,000 docs examined, 0 keys examined, 18,193 results
- single index: 13 ms, 18,193 docs examined, 18,193 keys examined, 18,193 results

Large scale:

- baseline: 111 ms, 500,000 docs examined, 0 keys examined, 90,288 results
- single index: 66 ms, 90,288 docs examined, 90,288 keys examined, 90,288 results

### Interpretation

This result is exactly what database theory predicts.

Without an index, MongoDB performs a collection scan. That means it must inspect every document in the collection to find the sports products.

With the single-field index on `category`, MongoDB no longer scans the whole collection. Instead, it walks the index and only touches the documents that actually belong to the category.

The strongest signal is not just the time drop from 111 ms to 66 ms at large scale. The stronger scientific signal is the structural change:

- baseline examined 500,000 documents
- index examined 90,288 documents

So the index reduces unnecessary work. The docs-examined-per-returned ratio falls from about 5.54 to 1.0. That means the indexed query is close to ideal: MongoDB mainly touches documents that it actually returns.

### Conclusion

Scenario A confirms that a simple equality filter benefits clearly from a single-field B-tree index.

## Scenario B: Shop Filter With Sorting

Query:

`{ category: "Electronics", isActive: true }` sorted by `{ price: -1 }`

Comparison:

- `baseline_none`
- `compound_bad_sort_first`
- `compound_esr`

### Measured Results

Small scale:

- baseline: 3 ms, 10,000 docs examined, sort stage present
- bad compound: 8 ms, 10,000 docs examined, 10,000 keys examined
- ESR compound: 1 ms, 1,435 docs examined, 1,435 keys examined

Medium scale:

- baseline: 35 ms, 100,000 docs examined, sort stage present
- bad compound: 115 ms, 100,000 docs examined, 100,000 keys examined
- ESR compound: 14 ms, 14,440 docs examined, 14,440 keys examined

Large scale:

- baseline: 179 ms, 500,000 docs examined, sort stage present
- bad compound: 764 ms, 500,000 docs examined, 500,000 keys examined
- ESR compound: 99 ms, 71,564 docs examined, 71,564 keys examined

### Interpretation

This is the clearest ESR result in the whole benchmark.

The baseline is expensive because it has to scan the collection and then sort the matching documents in memory.

The bad compound index is even worse. This is an important theoretical lesson: an index does not automatically improve performance. If the order of fields is wrong, MongoDB may still have to walk a huge part of the index and inspect a huge number of documents.

That is exactly what happens here:

- at large scale, the bad compound index still examines all 500,000 documents
- it also examines all 500,000 keys
- its runtime rises to 764 ms, which is far worse than baseline

The ESR index behaves very differently. Because equality fields come first and the sort field comes after them, MongoDB can use the index much more precisely.

At large scale:

- baseline examined 500,000 docs
- ESR examined 71,564 docs

That is a major reduction in work. The docs-examined-per-returned ratio falls to 1.0, which means the query is again close to ideal.

### Conclusion

Scenario B supports the ESR rule strongly. Field order in a compound index is not a minor detail. It is decisive for whether the index helps or hurts.

## Scenario C: Tag Search

Query:

`{ tags: "outdoor" }`

Comparison:

- `baseline_none`
- `multikey_tags`

### Measured Results

Small scale:

- baseline: 2 ms, 10,000 docs examined, 5,517 returned
- multikey: 3 ms, 5,517 docs examined, 5,517 keys examined

Medium scale:

- baseline: 28 ms, 100,000 docs examined, 53,981 returned
- multikey: 38 ms, 53,981 docs examined, 53,981 keys examined

Large scale:

- baseline: 143 ms, 500,000 docs examined, 269,504 returned
- multikey: 200 ms, 269,504 docs examined, 269,504 keys examined

### Interpretation

This scenario is more subtle than A, B, and D.

The multikey index works structurally. MongoDB does not scan the entire collection anymore. Instead, it uses the array index and limits the work to the matching tag entries.

But the tag `outdoor` is very common in the dataset. More than half of the documents match at every scale.

That means the query has low selectivity. The index still has to walk a very large number of keys and fetch a very large number of matching documents.

So the result is:

- structurally better
- not temporally better

This is scientifically useful, because it shows that index correctness and runtime improvement are not the same thing. An index can reduce collection scanning but still fail to improve latency when the predicate is too broad.

### Conclusion

Scenario C shows that multikey indexes are useful, but their practical benefit depends strongly on selectivity.

## Scenario D: Active Product Lookup

Query:

`{ productId: <active id>, isActive: true }`

Comparison:

- `baseline_none`
- `partial_product_active`

### Measured Results

Small scale:

- baseline: 2 ms, 10,000 docs examined, 1 returned
- partial index: below 1 ms, 1 doc examined, 1 key examined, 1 returned

Medium scale:

- baseline: 28 ms, 100,000 docs examined, 1 returned
- partial index: below 1 ms, 1 doc examined, 1 key examined, 1 returned

Large scale:

- baseline: 143 ms, 500,000 docs examined, 1 returned
- partial index: below 1 ms, 1 doc examined, 1 key examined, 1 returned

### Interpretation

This is the cleanest and strongest result in the benchmark.

The baseline query has to search the full collection to find one matching product. As the dataset grows, the cost grows with it.

The partial index behaves almost ideally. Because the query includes `isActive: true`, it satisfies the partial-filter requirement. That makes the partial index eligible for the query.

MongoDB can then jump directly to the indexed product id.

The result is nearly perfect:

- 1 key examined
- 1 document examined
- 1 document returned

The reported runtime is `0 ms` in the raw explain output, but this should be read as below the resolution threshold, not as a magical zero-cost query. In simple words, it means the query is so fast that MongoDB rounds it down to less than 1 millisecond.

### Conclusion

Scenario D validates the theoretical purpose of partial indexes very clearly. When the query matches the partial filter, MongoDB can use a smaller and more precise access path.

## Overall Interpretation

Across all scenarios, the benchmark supports five main theoretical conclusions.

### 1. Indexes reduce work when they match the query shape

Scenarios A, B, and D show that a well-chosen index reduces the number of examined documents dramatically.

### 2. The ESR rule matters

Scenario B shows that compound index field order is critical. A badly ordered index can be worse than no index at all.

### 3. Selectivity matters

Scenario C shows that even a correct index may not improve runtime if too many documents match the condition.

### 4. Structural metrics are stronger than timing alone

The most convincing evidence comes from `totalDocsExamined`, `totalKeysExamined`, and sort-stage behavior. These metrics reveal what MongoDB actually had to do.

### 5. Partial indexes can be extremely efficient

Scenario D shows the strongest possible case: one key examined, one document examined, one result returned.

## Final Takeaway In Simple Words

The results show that MongoDB indexes are not just about making queries "faster" in a vague sense.

They change how the database works internally.

- A good index means MongoDB looks at far fewer documents.
- A bad index can still create a lot of work.
- A broad query can remain expensive even with an index.
- A precise partial index can make a lookup almost perfect.

So the central lesson of this benchmark is:

MongoDB performance depends less on whether an index exists, and more on whether the index fits the exact query pattern.