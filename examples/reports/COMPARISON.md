# Performance Optimization Results

## Summary

OPT-001 inconclusive. Results cover the combined candidate. Isolate each change for attribution.

## Experimental Environment

**BENCH-001** · `{"items": true, "iterations": 10, "seed": 42, "size": 2000000, "timeout": 60, "warmups": 3, "workload": "squares-v1"}`

20261229T072719799920Z-unknown-858c0250 · 2026-12-29T07:27:19.799920+00:00 · Linux 7.0.0-56-generic x86_64 · AMD Ryzen AI 9 HX 370 w/ Radeon 890M (24 logical CPUs) · available bytes 60065075200 · Python runner 3.14.3 · revision — · dirty True

Reviewed settings `{"runtime": "CPython 3.14.3", "compiler": null, "flags": null, "dependencies": "stdlib", "gpu": null, "conditions": "serial fresh processes, CPU, default interpreter"}`

20261229T072722747722Z-unknown-87ac7320 · 2026-12-29T07:27:22.747722+00:00 · Linux 7.0.0-56-generic x86_64 · AMD Ryzen AI 9 HX 370 w/ Radeon 890M (24 logical CPUs) · available bytes 59887452160 · Python runner 3.14.3 · revision — · dirty True

Reviewed settings `{"runtime": "CPython 3.14.3", "compiler": null, "flags": null, "dependencies": "stdlib", "gpu": null, "conditions": "serial fresh processes, CPU, default interpreter"}`

## Changes Implemented

OPT-001 Stream squares into sum

## Correctness Results

passed (caller supplied)

## Benchmark Comparison

| Metric | Baseline | Optimized | Improvement | Status | Δ | Change % |
| --- | --- | --- | --- | --- | --- | --- |
| peak_rss_bytes (bytes) | 9.50088e+07 | 2.06316e+07 | 78.2846% | improved | -7.43772e+07 | -78.2846 |
| system_cpu_ms (ms) | 25.076 | 6.995 | — | unstable | -18.081 | -72.1048 |
| throughput (items/s) | 2.01016e+07 | 2.43225e+07 | — | unstable | 4.22099e+06 | 20.9983 |
| user_cpu_ms (ms) | 72.2135 | 72.9075 | — | unstable | 0.694 | 0.961039 |
| wall_time_ms (ms) | 99.4953 | 82.2667 | — | unstable | -17.2286 | -17.316 |

## Allocation Comparison

No matching measurements.

## Memory Consumption Comparison

peak_rss_bytes (improved)

## Runtime Comparison

system_cpu_ms (unstable), throughput (unstable), user_cpu_ms (unstable), wall_time_ms (unstable)

## Statistical Reliability

Medians shown. Raw changes are descriptive. Direction requires 10 complete samples per side, CV ≤ 10% and disjoint ranges. Gates use worst and best observed cross-pairs. No significance claim.

## Acceptance Criteria

| Task | Metric | Statistic | Operator | Target % | Raw change % | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| OPT-001 | peak_rss_bytes | median | decrease_at_least_percent | 50 | -78.2846 | pass |
| OPT-001 | wall_time_ms | median | increase_at_most_percent | 10 | -17.316 | inconclusive |

## Performance Regressions

None demonstrated for measured metrics.

## Remaining Opportunities

Check missing metrics and repeat uncertain comparisons under controlled load.

## Final Recommendation

Hold adoption pending review of tests, regressions and evidence.
