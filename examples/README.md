# Isolated workloads

Run from the repository root with the skill requirements installed.

```sh
python examples/python/demo.py
python examples/python/test_workload.py
mkdir -p build
g++ -std=c++17 -O2 examples/cpp/main.cpp -o build/copy
PERF_SIZE=100000 build/copy
PERF_SIZE=100000 ruby examples/ruby/main.rb
```

The Python demo uses two already isolated implementations of the same operation so rerunning it never edits source. It measures eager, records its list allocation, writes and validates the example plan, checks both implementations against a closed-form integer oracle, then measures streaming and renders a comparison. It creates a fresh .perf-review run and propagates the comparison exit code. The C++ vector copy and Ruby per-item hash are review candidates. Inspect optimized builds before assuming either allocation survives.

[Saved example](reports/COMPARISON.md) was measured locally on Linux, CPython 3.14.3, before the repository's first commit. See [conditions and baseline](reports/BENCHMARK.md), [review](reports/REVIEW.md), [plan](reports/PLAN.yaml) and the adjacent JSON files. The commands were `python examples/python/workload.py eager` and `python examples/python/workload.py streaming` with PERF_SIZE=2000000 and PERF_SEED=42, three warmups and ten fresh measured serial launches per variant. No random inputs or profiler. The two gates are example decision targets selected before measuring. The memory target passed, runtime was unstable and the overall outcome was inconclusive. This run illustrates process-level measurement and includes interpreter startup and the inherited RSS floor.
