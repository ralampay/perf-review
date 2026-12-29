# Contributing

Use a clean development environment from the README. Run these checks from the repository root.

```sh
python -m unittest discover -s tests -v
python examples/python/demo.py
```

If installed from the [Agent Skills reference implementation](https://github.com/agentskills/agentskills/tree/main/skills-ref), run `skills-ref validate skills/perf-review`. A demo exit of 3 or 4 records a negative or uncertain experiment. Investigate unexpected results and preserve the original targets.

Keep runtime resources inside skills/perf-review. Use standard library helpers where practical. For a metric include its units, direction, collector, observation scope, missing-data policy, matching schema and tests. Include a regression case for behavioral changes. Explain version migrations when changing contracts. Inspect generated artifacts for private data and machine-specific paths. Submit a small pull request with the tested environment, sample commands, raw evidence for performance claims, limitations and correctness checks. Do not commit local runs or profiler dumps.
