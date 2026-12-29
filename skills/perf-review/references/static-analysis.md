# Review a path

Map fan-out at each call, objects live together and repeated work per item. Read implementations before flagging apparent copies, lazy queries or cache misses. Look for framework memoization and compiler elimination. Test growth at representative small, normal and upper-bound sizes.

| Boundary | Inspect | Falsification |
|---|---|---|
| Collections | nested scans, sorting for one element, repeated concatenation, eager transformations | compare operation counts with input doubled |
| Lifetime | owners, listeners, queues, snapshots and missing close paths on error | repeat a fixed batch and drain |
| CPU | parsing, conversions, serialization and duplicate helper calls | sample stacks and count invocations |
| I/O | reopened files, synchronous calls in event loops, tiny reads, whole-file buffers, retries, duplicate transfers and unnecessary writes | count bytes and operations with warm and cold caches |
| Persistence | queries and instantiated rows per item | log normalized query counts across cardinalities |
| Workers | per-task startup, lock scopes, pool limits, queue caps | sweep worker count and inspect waits |

For I/O consider bounded buffering, request coalescing or streaming. Preserve flush, durability, cancellation, retry and partial failure semantics. Check whether data already sits in a process or OS cache. Record a file, lines, symbol, workload, evidence and verification for each independent root cause. Avoid speculative style changes.
