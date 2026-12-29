"""Run in isolation with the candidate pipeline.py directory on PYTHONPATH."""

import pipeline as job

assert job.first_seen([5, 1, 2, 1, 5]) == [5, 1, 2]
assert job.first_seen([]) == []
assert job.count_ids(iter([1, 1, 3])) == 3
assert job.normalize([]) == []
assert job.normalize([1, 2, 1]) == [0.25, 0.5, 0.25]
try:
    job.normalize([0])
except ZeroDivisionError:
    pass
else:
    raise AssertionError("silenced division error")
assert job.choose(iter([])) is None
assert job.choose([0, 1]) == 0
assert job.process([2, 3]) == 2
