# Database

Use a verified test database or an explicitly disposable benchmark database. Check resolved target before connecting. Never issue writes, migrations or execution analysis against production. Seed synthetic rows with realistic skew. Record engine, schema, indexes, statistics, cache state, isolation and pool size. Avoid logging bindings.

Count queries per request and per parent as cardinality changes. Group normalized statements to find N+1 and duplicate fetches. Compare rows read, columns returned, objects hydrated and bytes transferred. Inspect a safe explain plan for scans, join multiplication, spill and deep offsets. Execution analysis may run the statement. Separate checkout wait from execution time.

Test projections, preloading, deduplication, batching or keyset pagination independently. Check collation, stable tie-breaks, transaction boundaries, concurrent changes, callbacks and null behavior. Compare write cost before proposing an index. Larger batches may raise RSS or lock duration.
