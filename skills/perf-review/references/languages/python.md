# Python

Resolve pyproject.toml, lockfiles, interpreter and pytest or unittest configuration. In that environment run `python -m cProfile -o trial.prof app.py`, then `python -m pstats trial.prof` and enter `sort cumulative` and `stats 20`. Compare internal time with cumulative time. For lower intrusion when supported try `py-spy record -o stacks.svg -- python app.py`.

Start tracemalloc before the workload, take snapshots at equivalent boundaries and inspect `after.compare_to(before, "lineno")`. Also read get_traced_memory for peaks. Snapshot deltas omit freed temporaries and some native allocations. For native extensions use `python -m memray run --native -o trial.bin app.py` where available, then `python -m memray stats trial.bin`.

Check intermediate lists, generator exhaustion, retained closures, cache bounds, repeated serialization, hidden array copies and vectorization trade-offs. Use timeit.repeat for pure functions (GC normally disabled) or existing pytest-benchmark tests for repeatable cases. Fall back to the standard library and process measurements. Exclude profiling from ordinary runs.
