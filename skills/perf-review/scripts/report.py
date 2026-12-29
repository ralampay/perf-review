"""Render benchmark JSON or compare.py JSON to Markdown."""

import argparse
import json
import math
from pathlib import Path

from environment import cli, save
from validate_plan import load_bench


def fmt(x):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.6g}"
    return str(x).replace("|", "\\|").replace("\n", " ")


def table(headers, rows):
    def line(r):
        return "| " + " | ".join(map(fmt, r)) + " |"

    return "\n".join(
        [line(headers), line(["---"] * len(headers)), *(line(r) for r in rows)]
    )


def environment(d, hosts):
    return "\n\n".join(
        [
            f"**{d['id']}** · `{json.dumps(d['config'], sort_keys=True)}`",
            *(
                f"{h['run_id']} · {h['timestamp']} · {h['os']} {h['kernel']} {h['architecture']} · {h['cpu']} ({h['cores']} logical CPUs) · available bytes {fmt(h['available_ram_bytes'])} · Python runner {h['runner_python']} · revision {fmt(h['revision'])} · dirty {fmt(h['dirty'])}\n\nReviewed settings `{json.dumps(h['build'])}`"
                for h in hosts
            ),
        ]
    )


def median_interval(raw):
    # Exact, conservative sign interval for independent observations.
    n = len(raw)
    if n < 6 or n > 1000:
        return "—"
    values = sorted(raw)
    total = 0
    for i in range(n // 2 + 1):
        total += math.comb(n, i)
        if 40 * total > 2**n:
            return f"[{fmt(values[i - 1])}, {fmt(values[n - i])}]"


def benchmark(d):
    keys = ["mean", "median", "minimum", "maximum", "stdev", "cv"]
    rows = [
        [
            m["name"],
            m["unit"],
            m["status"],
            m["sample_count"],
            *((m["summary"] or {}).get(k) for k in keys),
            median_interval(m["raw"]),
            m["method"],
            m["scope"],
        ]
        for m in d["metrics"]
    ]
    return "\n\n".join(
        [
            "# Benchmark",
            "## Environment and workload",
            environment(d, [d["environment"]]),
            "## Measurements",
            table(
                [
                    "Metric",
                    "Unit",
                    "Status",
                    "N",
                    *keys,
                    "95% median CI",
                    "Method",
                    "Scope",
                ],
                rows,
            ),
            "## Limitations",
            "Median sign intervals assume independent, identically distributed launches (6–1000 observations). Uncontrolled drift invalidates coverage. Wall time includes launch and teardown. CPU and RSS depend on OS accounting. Raw samples remain in JSON. CV above 0.10 flags instability. No profiler overhead correction or request tail estimates.",
        ]
    )


def comparison(d):
    rows = d["metrics"]
    tasks = d["tasks"]

    def group(names):
        return (
            ", ".join(
                f"{r['metric']} ({r['status']})"
                for r in rows
                if any(r["metric"].startswith(n) for n in names)
            )
            or "No matching measurements."
        )

    checks = [
        [
            t["id"],
            c["metric"],
            c["statistic"],
            c["operator"],
            c["value"],
            c["observed"]["change_percent"],
            c["result"],
        ]
        for t in tasks
        for c in t["checks"]
    ]
    changes = (
        ", ".join(t["id"] + " " + t["status"] for t in tasks) or "No tasks supplied"
    )
    regressions = [r["metric"] for r in rows if r["status"] == "regressed"]
    parts = {
        "Summary": changes
        + ". Results cover the combined candidate. Isolate each change for attribution.",
        "Experimental Environment": environment(d, d["environments"]),
        "Changes Implemented": ", ".join(t["id"] + " " + t["title"] for t in tasks)
        or "Candidate supplied without task IDs.",
        "Correctness Results": d["correctness"] + " (caller supplied)",
        "Benchmark Comparison": table(
            [
                "Metric",
                "Baseline",
                "Optimized",
                "Improvement",
                "Status",
                "Δ",
                "Change %",
            ],
            [
                [
                    r["metric"] + " (" + r["unit"] + ")",
                    r["baseline"],
                    r["optimized"],
                    fmt(r["improvement_percent"]) + "%"
                    if r["status"] in ("improved", "regressed")
                    else "—",
                    r["status"],
                    r["delta"],
                    r["change_percent"],
                ]
                for r in rows
            ],
        ),
        "Allocation Comparison": group(("allocation", "allocated")),
        "Memory Consumption Comparison": group(("peak", "average", "retained", "gpu")),
        "Runtime Comparison": group(
            ("wall", "user", "system", "throughput", "p50", "p95", "p99")
        ),
        "Statistical Reliability": "Medians shown. Raw changes are descriptive. Direction requires 10 complete samples per side, CV ≤ 10% and disjoint ranges. Gates use worst and best observed cross-pairs. No significance claim.",
        "Acceptance Criteria": table(
            [
                "Task",
                "Metric",
                "Statistic",
                "Operator",
                "Target %",
                "Raw change %",
                "Gate",
            ],
            checks,
        )
        if checks
        else "No targets supplied.",
        "Performance Regressions": ", ".join(regressions)
        or "None demonstrated for measured metrics.",
        "Remaining Opportunities": "Check missing metrics and repeat uncertain comparisons under controlled load.",
        "Final Recommendation": "Review for adoption against the stated constraints."
        if tasks and all(t["status"] == "accepted" for t in tasks) and not regressions
        else "Hold adoption pending review of tests, regressions and evidence.",
    }
    return "# Performance Optimization Results" + "".join(
        f"\n\n## {k}\n\n{v}" for k, v in parts.items()
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=["benchmark", "comparison"])
    p.add_argument("input")
    p.add_argument("--output")
    args = p.parse_args()
    if args.kind == "benchmark":
        body = benchmark(load_bench(args.input))
    else:
        body = comparison(json.loads(Path(args.input).read_text(encoding="utf8")))
    save(args.output, body + "\n")


if __name__ == "__main__":
    cli(main)
