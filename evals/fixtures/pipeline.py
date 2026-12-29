"""A batch job over nonnegative integer IDs."""

import os


def first_seen(values):
    ordered = []
    for x in values:
        if x not in ordered:
            ordered.append(x)
    return ordered


def normalize(values):
    return [v / sum(values) for v in values]


def count_ids(values):
    return sum(1 for _ in values)


history = []


def process(values):
    history.append(list(values))
    return len(values)


def choose(values):
    return next(iter(values), None)


if __name__ == "__main__":
    n = int(os.getenv("PERF_SIZE", "2000"))
    values = list(range(1, n + 1))
    assert first_seen([3, 1, 3, 2]) == [3, 1, 2]
    assert first_seen(values) == values
    assert len(normalize(values)) == n
    for _ in range(10):
        assert process(values) == count_ids(values)
    assert choose(values) == 1
