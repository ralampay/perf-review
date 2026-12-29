# Experiment protocol

Choose the smallest boundary that reproduces the symptom and a larger one for confirmation. For a function or class use a native repeated harness with setup outside timing, consume the return and guard against compiler removal. For a service or component reset state between trials. For integration or request tests pin data, server and client versions, cache policy and network location. For batch runs validate counts and checksums. For concurrency fix arrivals, worker count, duration and error budget. Document cold versus warmed state.

Record a public workload version, sanitized argument array, fixture recipe or digest, scale, seed, build commands, flags, dependency versions, limits, CPU affinity, power policy and idle load in BENCHMARK.md. Use the same executable path across revisions or record the variant explicitly. Never store secrets in workload labels or metadata. A workload name alone cannot establish equivalence.

## Commands from the project root

Set S to the absolute installed scripts directory. Prepare a reviewed build.json with public strings for runtime, compiler, flags, dependencies, gpu and conditions as applicable. Pass the same metadata to both helpers, or omit both metadata flags if unavailable.

```sh
R=$(python "$S/environment.py" --init --metadata build.json)
python "$S/benchmark.py" --environment "$R/environment.json" --metadata build.json \
  --workload batch-v1 --size 10000 --items --output "$R/baseline.json" -- python driver.py
python "$S/report.py" benchmark "$R/baseline.json" --output "$R/BENCHMARK.md"
```

For candidate runs omit --environment, use the candidate command and a new optimized.json. Call report.py before adding manual notes. Preserve the baseline run_id in findings and plan. Use a separate run and plan per workload in schema 1.0.

Each launch receives PERF_SIZE and PERF_SEED. Confirm the driver reads them where relevant. Size defaults to 1 and seed to 42. Only use --items if size equals successful completions. Default 3 discarded warmups prime OS caches, then 10 fresh measured launches, each with a 60 second timeout. No in-process JIT warming across launches. Verify correctness separately. Workload output is discarded. Capture failures using an isolated, redacted diagnostic run.

## Interpretation

Wall time includes process and timer overhead. Measure an empty driver with the same runtime to estimate time and RSS floors. If the candidate approaches that RSS floor, confirm with a post-exec measurement or heap profiler. Never subtract peaks. Batch short operations. wait4 returns child accounting which may include reaped descendants. Peak RSS can include inherited launch memory and does not sum concurrent workers. Linux reports KiB and macOS bytes, normalized to bytes. No CPU or RSS claim on unsupported systems. Linux MemAvailable is host data, check container limits separately.

For additional metrics use benchmark.py's metric(name, raw, method, scope) with one value per launch in UNITS. Store in metrics and validate with report.py. Use sampled resident bytes at fixed intervals for average RSS, allocator counters for counts and bytes, live heap after drain for retained bytes, GC hooks for count and pause duration, OS counters for physical disk bytes, normalized statement events for query count and synchronized device counters for GPU. Keep instrumented files separate. Derive latency from per-request timings inside each launch. Record request N and quantile estimator separately. Require at least 20 expected observations in the relevant tail (400 for p95, 2000 for p99), more with dependence. Ten process launches cannot establish request tails.

Inspect raw order, drift, outliers, mean, median, min, max, sample SD and CV. Sign intervals assume independent identical samples. Compare medians descriptively. Raw change is 100 × (candidate − baseline) / baseline. Improvement reverses sign except for throughput. Zero baselines have only absolute differences. The helper withholds direction with missing samples, fewer than ten, CV above 10% or overlapping ranges. A gate passes only if every observed cross-pair meets it and fails if all miss. Mixed results are inconclusive. These conservative screens are not significance tests. Avoid selecting favorable trials. Pre-plan repeats and report all runs.

## Revisions

Resolve each Git ref to a SHA, prepare separate disposable clones or detached worktrees at those SHAs, inspect both builds and use identical external drivers. Never switch the user's checkout. Validate equivalent output and inputs. Alternate launch blocks across revisions on one idle machine. Compare each matched pair, retain raw files and report conflicting results. If flags, runtime, hardware, data or instrumentation differ, fix the mismatch or stop short of attribution.

## Instrumented driver protocol

Use a separate run with one or more `--collect metric:method:scope` flags. These labels must be public and contain only letters, digits, underscores, dots or hyphens. Each launch (including warmups) writes a small JSON object to the temporary file named by PERF_METRICS_FILE. For example, with `--collect query_count:notifications:request` a Python driver can write

```python
with open(os.environ["PERF_METRICS_FILE"], "w") as output:
    json.dump({"query_count": observed_count}, output)
```

Use only keys requested plus request_count for quantiles. Values must be finite, nonnegative and in the units in benchmark.py. A null or missing value in any measured launch makes that counter unavailable. For p50_latency_ms, p95_latency_ms and p99_latency_ms the driver must supply the integer request_count for that launch (minimum 40, 400 and 2000 respectively). Keep the request counts and estimator in the experiment log. Instrumentation and this file write add overhead. Compare only equally instrumented runs and verify gains in a separate ordinary run.
