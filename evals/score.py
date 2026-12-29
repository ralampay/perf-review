"""Score one independently labeled trial with optional compare.py evidence."""

import argparse
import json
from pathlib import Path


def ratio(n, d):
    return n / d if d else None


def score(trial, comparison=None):
    truth = json.loads(
        Path(__file__).with_name("rubrics").joinpath("truth.json").read_text()
    )[trial["fixture"]]
    positives = {k for k, v in truth.items() if v}
    negatives = truth.keys() - positives
    tp = set(trial["matched"])
    fp = set(trial["false_alarms"])
    extra = trial["extra_false_positives"]
    if (
        not tp <= positives
        or not fp <= negatives
        or type(extra) != int
        or extra < 0
        or trial["configuration"] not in list("ABCDE")
    ):
        raise ValueError("invalid adjudication")
    calls = len(tp) + len(fp) + extra
    result = dict(
        trial,
        precision=ratio(len(tp), calls),
        recall=ratio(len(tp), len(positives)),
        f1=ratio(2 * len(tp), calls + len(positives)),
        false_positive_rate=ratio(len(fp), len(negatives)),
    )
    metrics = {
        r["metric"]: r["improvement_percent"]
        for r in (comparison or {}).get("metrics", [])
        if r["status"] in ("improved", "regressed")
    }
    for name in (
        "peak_rss_bytes",
        "allocation_count",
        "allocated_bytes",
        "wall_time_ms",
        "throughput",
    ):
        result[name + "_improvement_percent"] = metrics.get(name)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("trial", type=Path)
    p.add_argument("--comparison", type=Path)
    a = p.parse_args()
    print(
        json.dumps(
            score(
                json.loads(a.trial.read_text()),
                json.loads(a.comparison.read_text()) if a.comparison else None,
            ),
            indent=2,
            allow_nan=False,
        )
    )
