"""Run the isolated two-variant example from the repository root."""

import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills/perf-review"
PYTHON = sys.executable
WORK = "examples/python/workload.py"


def script(name, *args, check=True):
    return subprocess.run(
        [PYTHON, SKILL / "scripts" / (name + ".py"), *args], cwd=ROOT, check=check
    ).returncode


def main():
    with tempfile.TemporaryDirectory() as tmp:
        metadata = Path(tmp) / "metadata.json"
        metadata.write_text(
            json.dumps(
                dict(
                    runtime=platform.python_implementation()
                    + " "
                    + platform.python_version(),
                    dependencies="stdlib",
                    conditions="serial fresh processes, CPU, default interpreter",
                )
            )
        )

        def measure(mode, path):
            script(
                "benchmark",
                "--workload",
                "squares-v1",
                "--size",
                "2000000",
                "--items",
                "--metadata",
                metadata,
                "--output",
                path,
                "--",
                PYTHON,
                WORK,
                mode,
            )

        base = Path(tmp) / "base.json"
        measure("eager", base)
        env = json.loads(base.read_text())["environment"]
        run = ROOT / ".perf-review/runs" / env["run_id"]
        run.mkdir(parents=True)
        print(run, flush=True)

        def write(name, content):
            (run / name).write_text(content, encoding="utf8")

        write("baseline.json", base.read_text())
        write("environment.json", json.dumps(env, indent=2) + "\n")
        script(
            "report",
            "benchmark",
            run / "baseline.json",
            "--output",
            run / "BENCHMARK.md",
        )
        finding = dict(
            id="PERF-001",
            title="All squares retained until sum",
            category="memory",
            severity="medium",
            confidence="high",
            evidence_status="statically_confirmed",
            file=WORK,
            line_start=7,
            line_end=9,
            symbol="eager",
            problem="A one-pass consumer waits for a full list.",
            root_cause="Eager list construction",
            evidence=["Line 8 builds size integers before line 9 reduces them."],
            current_complexity="O(n) time and O(n) live elements",
            proposed_complexity="O(n) time and O(1) live elements",
            recommendation="Stream the squares.",
            example="return sum(i*i for i in range(size))",
            benefits="Bound live objects",
            trade_offs="Generator resume overhead",
            risks="Iteration order or boundary changes",
            verification="Check integer oracle then repeat squares-v1.",
            benchmark_ids=["BENCH-001"],
            priority=1,
            rationale="Single large allocation site on every call with a local change.",
        )
        write(
            "findings.json",
            json.dumps(
                dict(schema_version="1.0", run_id=env["run_id"], findings=[finding]),
                indent=2,
            )
            + "\n",
        )
        plan = yaml.safe_load((SKILL / "assets/PLAN.yaml.template").read_text())
        plan["review"]["run_id"] = env["run_id"]
        plan["project"]["revision"] = env["revision"] or "unknown"
        write("PLAN.yaml", yaml.safe_dump(plan, sort_keys=False))
        baseline = json.loads(base.read_text())
        table = "\n".join(
            f"| {m['name']} | {m['value']} | {m['unit']} |" for m in baseline["metrics"]
        )
        write(
            "REVIEW.md",
            f"""# Performance Engineering Review

## Executive Summary
Stream squares to reduce the live set. Verify generator overhead.

## Scope
`{WORK}`, eager function, squares-v1 with 2,000,000 elements at {plan["project"]["revision"]}.

## Environment
{env["os"]} on {env["cpu"]}, Python {env["runner_python"]}. See BENCHMARK.md for settings.

## Baseline Measurements
| Metric | Median | Unit |
|---|---|---|
{table}

## Findings Summary
| ID | Finding | Category | Severity | Evidence | Priority |
|---|---|---|---|---|---|
| PERF-001 | All squares retained until sum | memory | medium | statically_confirmed | 1 |

## Detailed Findings
### PERF-001 — All squares retained until sum
- Location {WORK} lines 7–9 in eager
- Severity medium
- Confidence high
- Evidence status statically_confirmed

#### Problem
{finding["problem"]}

#### Evidence
{finding["evidence"][0]}

#### Root Cause
{finding["root_cause"]}

#### Current Implementation
`squares = [i * i for i in range(size)]`

#### Recommended Implementation
`{finding["example"]}`

#### Expected Impact
Reduce live elements from linear to constant while retaining linear time.

#### Trade-offs
{finding["trade_offs"]}. Check range boundaries.

#### Validation
Run python examples/python/test_workload.py and repeat BENCH-001 with streaming.

## Recommended Implementation Order
{finding["rationale"]}

## Limitations
Single synthetic workload. Process RSS includes Python startup.

## Conclusion
Test OPT-001 in isolation.
""",
        )
        script("validate_plan", run / "PLAN.yaml")
        subprocess.run(
            [PYTHON, "examples/python/test_workload.py"], cwd=ROOT, check=True
        )
        measure("streaming", run / "optimized.json")
        code = script(
            "compare",
            run / "baseline.json",
            run / "optimized.json",
            "--plan",
            run / "PLAN.yaml",
            "--task",
            "OPT-001",
            "--tests",
            "passed",
            "--output",
            run / "comparison.json",
            check=False,
        )
        if code not in (0, 3, 4):
            raise SystemExit(code)
        script(
            "report",
            "comparison",
            run / "comparison.json",
            "--output",
            run / "COMPARISON.md",
        )
        raise SystemExit(code)


if __name__ == "__main__":
    main()
