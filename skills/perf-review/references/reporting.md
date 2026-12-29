# Evidence record

Use assets/REVIEW.md.template and schemas/findings.schema.json. Record schema_version "1.0", run_id and findings (possibly empty). Keep stable PERF-001 style IDs across reruns for the same cause. Give repository-relative paths, inclusive line numbers and specific symbols. Include small safe excerpts, complexity with defined variables or an explanation of uncertainty, risks and an executable validation procedure. Keep benchmark_ids empty until linked. Cross-check totals and priority with the JSON.

- hypothesis means a plausible mechanism. statically_confirmed establishes a source property. profiler_confirmed links it to a measured path. benchmark_confirmed requires a controlled test of that cause. Use inconclusive for contradictory or insufficient experiments.
- Severity reflects consequences from low local cost through medium recurring waste and high budget risk to critical exhaustion or outage. Confidence reflects support for attribution (low, medium, high). A critical hypothesis may have low confidence.
- Order by demonstrated impact, frequency, confidence, effort, risk and maintainability. Give a reason per rank and separate targets from observations.

PROFILE.md should state revision, entry point, instrument, collection settings, workload, warmup, sample scope, sanitized artifact links, hot stacks or ownership chains, overhead estimate or unknown, uncertainty and follow-up. Exclude sensitive paths, payloads and bindings. Keep diagnostic timings separate.

Use report.py for measured tables. Supplement with assets/BENCHMARK.md.template and assets/COMPARISON.md.template. Mark absent data unavailable. Include correctness evidence and the reason for every disposition. Link raw JSON and identify instrumented data.
