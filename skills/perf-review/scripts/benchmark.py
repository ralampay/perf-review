"""Time an inspected argv after -- in fresh processes. Discards all child output."""

import argparse
import json
import math
import os
import re
import signal
import statistics as stats
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from environment import capture, cli, save

UNITS = {
    "wall_time_ms": "ms",
    "user_cpu_ms": "ms",
    "system_cpu_ms": "ms",
    "peak_rss_bytes": "bytes",
    "average_rss_bytes": "bytes",
    "allocation_count": "allocations",
    "allocated_bytes": "bytes",
    "retained_bytes": "bytes",
    "gc_count": "collections",
    "gc_duration_ms": "ms",
    "throughput": "items/s",
    "p50_latency_ms": "ms",
    "p95_latency_ms": "ms",
    "p99_latency_ms": "ms",
    "disk_read_bytes": "bytes",
    "disk_write_bytes": "bytes",
    "query_count": "queries",
    "gpu_allocated_bytes": "bytes",
    "gpu_reserved_bytes": "bytes",
}
NATIVE = list(UNITS)[:4]


def summarize(values):
    if not values:
        return None
    mean = stats.mean(values)
    sd = stats.stdev(values) if len(values) > 1 else None
    return dict(
        mean=mean,
        median=stats.median(values),
        minimum=min(values),
        maximum=max(values),
        stdev=sd,
        cv=sd / mean if mean and sd is not None else None,
    )


def metric(name, values, method, scope):
    summary = summarize(values)
    return dict(
        name=name,
        unit=UNITS[name],
        method=method,
        scope=scope,
        sample_count=len(values),
        status="available" if values else "unavailable",
        value=summary["median"] if values else None,
        raw=values,
        summary=summary,
    )


def run(cmd, env, timeout):
    posix = os.name == "posix"
    expired = threading.Event()
    start = time.perf_counter_ns()
    proc = subprocess.Popen(
        cmd,
        env=env,
        start_new_session=posix,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    def stop():
        expired.set()
        try:
            if posix:
                os.killpg(proc.pid, signal.SIGKILL)
            else:
                proc.kill()
        except ProcessLookupError:
            pass

    timer = threading.Timer(timeout, stop)
    timer.start()
    usage = None
    try:
        if hasattr(os, "wait4"):
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
        else:
            proc.wait()
        elapsed = (time.perf_counter_ns() - start) / 1e6
    except BaseException:
        stop()
        proc.wait()
        raise
    finally:
        timer.cancel()
        timer.join()
    if expired.is_set() or elapsed > timeout * 1000:
        raise SystemExit("workload timed out")
    if proc.returncode:
        raise SystemExit(f"workload exited {proc.returncode}")
    result = {"wall_time_ms": elapsed}
    if usage:
        result.update(
            user_cpu_ms=usage.ru_utime * 1000, system_cpu_ms=usage.ru_stime * 1000
        )
        if sys.platform in ("linux", "darwin") and usage.ru_maxrss:
            result["peak_rss_bytes"] = usage.ru_maxrss * (
                1024 if sys.platform == "linux" else 1
            )
    return result


def launch(command, env, timeout, collectors):
    """Read only requested numeric counters from a private, per-launch file."""
    if not collectors:
        return run(command, env, timeout)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "counters.json"
        row = run(command, dict(env, PERF_METRICS_FILE=str(path)), timeout)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
            raise ValueError("expected a small regular PERF_METRICS_FILE")
        counters = json.loads(path.read_text(encoding="utf8"))
        if not isinstance(counters, dict) or counters.keys() - collectors.keys() - {
            "request_count"
        }:
            raise ValueError("unexpected counter keys")
        for name, value in counters.items():
            if value is None:
                continue
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError("expected finite nonnegative counters")
            if name in collectors:
                row[name] = value
        requests = counters.get("request_count")
        for percentile, minimum in (("p50", 40), ("p95", 400), ("p99", 2000)):
            name = percentile + "_latency_ms"
            if name in row and (type(requests) != int or requests < minimum):
                del row[name]
        return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--id", default="BENCH-001", help="stable workload ID")
    p.add_argument(
        "--workload", required=True, help="public fixture/version identifier"
    )
    p.add_argument("--size", type=int, default=1)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--warmups", type=int, default=3)
    p.add_argument("--iterations", type=int, default=10)
    p.add_argument("--timeout", type=float, default=60, help="seconds per launch")
    p.add_argument(
        "--items",
        action="store_true",
        help="size equals completed items per launch, derive throughput",
    )
    p.add_argument("--metadata", help="public build JSON, see environment.py")
    p.add_argument("--output", help="new JSON file, default stdout")
    p.add_argument("command", nargs=argparse.REMAINDER)
    p.add_argument(
        "--environment", help="reuse an initialized environment.json for the baseline"
    )
    p.add_argument(
        "--collect",
        action="append",
        default=[],
        metavar="METRIC:METHOD:SCOPE",
        help="read driver counters from PERF_METRICS_FILE (repeatable)",
    )
    a = p.parse_args()
    collectors = {}
    for spec in a.collect:
        if not re.fullmatch(r"[a-z0-9_]+(:[A-Za-z0-9_.-]{1,64}){2}", spec):
            p.error("expected metric:method:scope labels")
        name, method, scope = spec.split(":")
        if (
            name not in UNITS
            or name in NATIVE
            or name == "throughput"
            or name in collectors
        ):
            p.error("unknown, built-in or duplicate metric")
        collectors[name] = (method, scope)

    cmd = a.command[1:]
    if (
        not cmd
        or a.command[0] != "--"
        or a.size < 1
        or a.warmups < 0
        or a.iterations < 1
        or not 0 < a.timeout <= threading.TIMEOUT_MAX
        or not re.fullmatch(r"BENCH-[0-9]{3,}", a.id)
        or not re.fullmatch(r"[\w.-]{1,80}", a.workload, re.ASCII)
    ):
        p.error("invalid configuration or missing -- command")
    if a.output and Path(a.output).exists():
        p.error("output already exists")
    host = capture(a.metadata)
    if a.environment:
        initial = json.loads(Path(a.environment).read_text(encoding="utf8"))
        if not isinstance(initial, dict) or not re.fullmatch(
            r"[0-9]{8}T[0-9]{12}Z-(unknown|[0-9a-f]{12})-[0-9a-f]{8}",
            str(initial.get("run_id", "")),
        ):
            p.error("invalid environment run identifier")
        for key in host.keys() - {"available_ram_bytes", "timestamp", "run_id"}:
            if initial.get(key) != host[key]:
                p.error("environment changed: " + key)
        host["run_id"] = initial["run_id"]
    config = {
        k: vars(a)[k]
        for k in (
            "size",
            "seed",
            "iterations",
            "warmups",
            "timeout",
            "workload",
            "items",
        )
    }
    env = dict(os.environ, PERF_SIZE=str(a.size), PERF_SEED=str(a.seed))
    env.pop("PERF_METRICS_FILE", None)
    if collectors:
        config["collect"] = sorted(a.collect)
    for _ in range(a.warmups):
        launch(cmd, env, a.timeout, collectors)
    rows = [launch(cmd, env, a.timeout, collectors) for _ in range(a.iterations)]
    metrics = [
        metric(
            name,
            [r[name] for r in rows if name in r],
            "perf_counter_ns" if i == 0 else "wait4",
            "child process per launch",
        )
        for i, name in enumerate(NATIVE)
    ]
    for name, (method, scope) in collectors.items():
        values = [r[name] for r in rows if name in r]
        metrics.append(
            metric(name, values if len(values) == len(rows) else [], method, scope)
        )
    if a.items:
        metrics.append(
            metric(
                "throughput",
                [a.size * 1000 / r["wall_time_ms"] for r in rows],
                "size/wall seconds",
                "completed items per launch",
            )
        )
    save(
        a.output,
        dict(
            schema_version="1.0",
            id=a.id,
            environment=host,
            config=config,
            metrics=metrics,
        ),
    )


if __name__ == "__main__":
    cli(main)
