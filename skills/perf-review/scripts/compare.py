"""Compare one workload. Exit 3 for failed gates, 4 for uncertain gates."""

import argparse

from environment import cli, save
from validate_plan import index, load_bench, load_plan, require


def difference(a, b, name, stat="median"):
    row = dict(
        metric=name,
        unit=(a or b)["unit"],
        statistic=stat,
        baseline=None,
        optimized=None,
        delta=None,
        change_percent=None,
        improvement_percent=None,
        status="unavailable",
        range_percent=None,
    )
    for key, m in (("baseline", a), ("optimized", b)):
        if m and m["summary"]:
            row[key] = m["summary"][stat]
    x, y = row["baseline"], row["optimized"]
    if x is None or y is None:
        return row
    require(
        all(a[k] == b[k] for k in ("scope", "unit", "method")),
        "different measurement methods or scope",
    )
    row["delta"] = y - x
    if not x:
        row["status"] = "zero baseline"
        return row
    direction = 1 if name == "throughput" else -1
    change = (y - x) / x * 100
    row.update(
        change_percent=change,
        improvement_percent=direction * change,
        status="inconclusive",
    )
    if min(a["sample_count"], b["sample_count"]) < 10:
        return row
    if any((m["summary"]["cv"] or 0) > 0.10 for m in (a, b)):
        row["status"] = "unstable"
        return row
    if min(a["raw"]) == 0:
        return row
    lo, hi = sorted(
        [
            direction * (min(b["raw"]) / max(a["raw"]) - 1) * 100,
            direction * (max(b["raw"]) / min(a["raw"]) - 1) * 100,
        ]
    )
    row["range_percent"] = [lo, hi]
    if lo > 0:
        row["status"] = "improved"
    if hi < 0:
        row["status"] = "regressed"
    return row


def gate(row, c):
    bounds = row["range_percent"]
    if bounds is None:
        return "inconclusive"
    target = c["value"] * (1 if "at_least" in c["operator"] else -1)
    if bounds[0] >= target - 1e-10:
        return "pass"
    if bounds[1] < target - 1e-10:
        return "fail"
    return "inconclusive"


def compare(a, b, tasks=(), tests="unknown"):
    require(a["id"] == b["id"] and a["config"] == b["config"], "incompatible workloads")
    hosts = [x["environment"] for x in (a, b)]
    for k in ("os", "kernel", "architecture", "cpu", "cores", "runner_python", "build"):
        require(hosts[0][k] == hosts[1][k], f"incompatible {k}")
    left, right = [index(x["metrics"], "name") for x in (a, b)]

    def diff(name, stat="median"):
        row = difference(left.get(name), right.get(name), name, stat)
        if any(
            m.get(name, {}).get("sample_count") != a["config"]["iterations"]
            for m in (left, right)
        ):
            row.update(status="unavailable", range_percent=None)
        return row

    rows = [diff(n) for n in sorted(left.keys() | right.keys())]
    outcomes = []
    for task in tasks:
        checks = []
        for c in task["acceptance_criteria"]:
            d = diff(c["metric"], c["statistic"])
            checks.append(dict(**c, result=gate(d, c), observed=d))
        results = {x["result"] for x in checks}
        if tests == "failed" or "fail" in results:
            status = "rejected"
        elif tests != "passed":
            status = "blocked"
        elif "inconclusive" in results:
            status = "inconclusive"
        else:
            status = "accepted"
        outcomes.append(
            dict(id=task["id"], title=task["title"], status=status, checks=checks)
        )
    return dict(
        id=a["id"],
        config=a["config"],
        environments=hosts,
        metrics=rows,
        tasks=outcomes,
        correctness=tests,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline")
    p.add_argument("optimized")
    p.add_argument("--output")
    p.add_argument("--plan")
    p.add_argument("--task", action="append", help="repeat for cumulative evaluation")
    p.add_argument(
        "--tests", choices=["unknown", "passed", "failed"], default="unknown"
    )
    args = p.parse_args()
    a, b = load_bench(args.baseline), load_bench(args.optimized)
    tasks = []
    if bool(args.task) != bool(args.plan):
        p.error("specify both --plan and --task")
    if args.plan:
        plan, original, _ = load_plan(args.plan)
        require(a == original, "plan baseline mismatch")
        available = index(plan["tasks"], "id")
        tasks = [available[k] for k in args.task]
    result = compare(a, b, tasks, args.tests)
    save(args.output, result)
    states = {t["status"] for t in result["tasks"]}
    if "rejected" in states or args.tests == "failed":
        raise SystemExit(3)
    if states - {"accepted"}:
        raise SystemExit(4)


if __name__ == "__main__":
    cli(main)
