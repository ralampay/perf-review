# Benchmark

## Environment and workload

**BENCH-001** · `{"items": true, "iterations": 10, "seed": 42, "size": 2000000, "timeout": 60, "warmups": 3, "workload": "squares-v1"}`

20261229T072719799920Z-unknown-858c0250 · 2026-12-29T07:27:19.799920+00:00 · Linux 7.0.0-56-generic x86_64 · AMD Ryzen AI 9 HX 370 w/ Radeon 890M (24 logical CPUs) · available bytes 60065075200 · Python runner 3.14.3 · revision — · dirty True

Reviewed settings `{"runtime": "CPython 3.14.3", "compiler": null, "flags": null, "dependencies": "stdlib", "gpu": null, "conditions": "serial fresh processes, CPU, default interpreter"}`

## Measurements

| Metric | Unit | Status | N | mean | median | minimum | maximum | stdev | cv | 95% median CI | Method | Scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wall_time_ms | ms | available | 10 | 98.9992 | 99.4953 | 86.9638 | 111.673 | 9.12003 | 0.0921222 | [89.6212, 109.876] | perf_counter_ns | child process per launch |
| user_cpu_ms | ms | available | 10 | 72.0494 | 72.2135 | 55.445 | 86.019 | 10.6057 | 0.1472 | [60.637, 85.872] | wait4 | child process per launch |
| system_cpu_ms | ms | available | 10 | 26.1651 | 25.076 | 23.005 | 30.693 | 2.81182 | 0.107464 | [23.04, 29.821] | wait4 | child process per launch |
| peak_rss_bytes | bytes | available | 10 | 9.50424e+07 | 9.50088e+07 | 94666752 | 95244288 | 182700 | 0.0019223 | [94941184, 95240192] | wait4 | child process per launch |
| throughput | items/s | available | 10 | 2.03578e+07 | 2.01016e+07 | 1.79094e+07 | 2.29981e+07 | 1.88078e+06 | 0.0923858 | [1.82024e+07, 2.23161e+07] | size/wall seconds | completed items per launch |

## Limitations

Median sign intervals assume independent, identically distributed launches (6–1000 observations). Uncontrolled drift invalidates coverage. Wall time includes launch and teardown. CPU and RSS depend on OS accounting. Raw samples remain in JSON. CV above 0.10 flags instability. No profiler overhead correction or request tail estimates.
