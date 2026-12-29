"""Capture allowlisted host data and reviewed build metadata."""

import argparse
import datetime
import json
import os
import platform
import re
import subprocess
import sys
import uuid
from pathlib import Path


def save(path, data):
    body = (
        data
        if isinstance(data, str)
        else json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
    if path is None:
        sys.stdout.write(body)
    else:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with path.open("x", encoding="utf8") as f:
            f.write(body)


def cli(main):
    try:
        main()
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        ArithmeticError,
        RecursionError,
    ) as exc:
        sys.exit(f"Error: {exc}")


def git(*args):
    try:
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
            stderr=subprocess.DEVNULL,
            timeout=5,
            text=True,
        ).strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None


def capture(metadata=None):
    extra = json.loads(Path(metadata).read_text(encoding="utf8")) if metadata else {}
    build = dict.fromkeys(
        ["runtime", "compiler", "flags", "dependencies", "gpu", "conditions"]
    )
    if (
        not isinstance(extra, dict)
        or extra.keys() - build.keys()
        or any(
            not isinstance(v, str)
            or not v.strip()
            or re.search(r"(?i)secret|password|token|api.?key|://|[\r\n]", v)
            for v in extra.values()
        )
    ):
        raise ValueError("provide only reviewed, non-sensitive build fields")
    build.update(extra)
    sha = git("rev-parse", "--verify", "HEAD")
    status = git(
        "status",
        "--porcelain",
        "--untracked-files=normal",
        "--",
        ".",
        ":(exclude).perf-review/**",
    )
    cpu = platform.processor() or platform.machine()
    ram = None
    if sys.platform.startswith("linux"):
        try:
            cpu = next(
                (
                    s.partition(":")[2].strip()
                    for s in Path("/proc/cpuinfo").read_text().splitlines()
                    if s.startswith("model name")
                ),
                cpu,
            )
            ram = next(
                int(s.split()[1]) * 1024
                for s in Path("/proc/meminfo").read_text().splitlines()
                if s.startswith("MemAvailable:")
            )
        except (OSError, StopIteration, ValueError):
            pass
    now = datetime.datetime.now(datetime.timezone.utc)
    return dict(
        run_id=now.strftime("%Y%m%dT%H%M%S%fZ")
        + "-"
        + (sha or "unknown")[:12]
        + "-"
        + uuid.uuid4().hex[:8],
        timestamp=now.isoformat(),
        os=platform.system(),
        kernel=platform.release(),
        architecture=platform.machine(),
        cpu=cpu,
        cores=os.cpu_count(),
        available_ram_bytes=ram,
        runner_python=platform.python_version(),
        revision=sha,
        dirty=None if status is None else bool(status),
        build=build,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--metadata",
        help="reviewed JSON with runtime, compiler, flags, dependencies, gpu, conditions strings",
    )
    p.add_argument("--output", help="new JSON path, default stdout")
    p.add_argument(
        "--init", action="store_true", help="create run directory and print path"
    )
    a = p.parse_args()
    env = capture(a.metadata)
    if a.init:
        if a.output:
            p.error("choose --init or --output")
        root = Path(".perf-review/runs") / env["run_id"]
        save(root / "environment.json", env)
        print(root)
    else:
        save(a.output, env)


if __name__ == "__main__":
    cli(main)
