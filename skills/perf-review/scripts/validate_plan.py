"""Validate PLAN.yaml, its local artifacts and dependency graph without running commands."""

import argparse
import json
import math
from graphlib import TopologicalSorter
from pathlib import Path, PureWindowsPath

from benchmark import metric
from environment import cli


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(
            isinstance(key, str) and key not in result, "duplicate or non-string key"
        )
        result[key] = value
    return result


def check(data, kind):
    try:
        import jsonschema
    except ImportError:
        raise SystemExit("Install requirements.txt for jsonschema")
    schema = Path(__file__).resolve().parents[1] / "schemas" / (kind + ".schema.json")
    json.dumps(data, allow_nan=False)
    error = next(
        jsonschema.Draft202012Validator(json.loads(schema.read_text())).iter_errors(
            data
        ),
        None,
    )
    if error:
        raise ValueError(f"{kind} {error.json_path}: {error.validator} failed")
    return data


def read(path, kind):
    raw = Path(path).read_text(encoding="utf8")
    if kind == "plan":
        try:
            import yaml
        except ImportError:
            raise SystemExit("Install requirements.txt for PyYAML")

        class Loader(yaml.SafeLoader):
            def construct_mapping(self, node, deep=False):
                return unique(self.construct_pairs(node, deep))

        try:
            require(
                not any(isinstance(t, yaml.tokens.AliasToken) for t in yaml.scan(raw)),
                "YAML aliases unsupported",
            )
            data = yaml.load(raw, Loader=Loader)
        except yaml.YAMLError:
            raise ValueError("invalid YAML") from None
    else:
        data = json.loads(raw, object_pairs_hook=unique)
    return check(data, kind)


def index(rows, key):
    result = {r[key]: r for r in rows}
    require(len(result) == len(rows), f"duplicate {key}")
    return result


def load_bench(path):
    b = read(path, "benchmark")
    for name, m in index(b["metrics"], "name").items():
        expected = metric(name, m["raw"], m["method"], m["scope"])
        # Allow last-bit differences across Python versions for derived statistics.
        if expected["summary"] and m["summary"]:
            for key, value in expected["summary"].items():
                saved = m["summary"][key]
                if (
                    saved is not None
                    and value is not None
                    and math.isclose(saved, value, rel_tol=1e-12)
                ):
                    expected["summary"][key] = saved
        require(
            m == expected,
            f"inconsistent metric {name}",
        )
        require(len(m["raw"]) <= b["config"]["iterations"], "too many samples")
    for spec in b["config"].get("collect", []):
        name, method, scope = spec.split(":")
        record = index(b["metrics"], "name").get(name)
        require(
            record and (record["method"], record["scope"]) == (method, scope),
            "counter metadata mismatch",
        )
    return b


def safe(name):
    require(
        not PureWindowsPath(name).drive
        and not name.startswith("/")
        and "\\" not in name
        and ":" not in name
        and all(x not in ("", ".", "..") for x in name.split("/")),
        "unsafe relative path",
    )
    return Path(name)


def load_plan(path):
    p = read(path, "plan")
    root = Path(path).resolve().parent
    review = p["review"]
    paths = {}
    for k in ("findings", "baseline", "report"):
        target = (root / safe(review[k])).resolve()
        require(target.is_relative_to(root) and target.is_file(), f"invalid {k} path")
        paths[k] = target
    require(len(set(paths.values())) == 3, "overlapping artifacts")
    f = read(paths["findings"], "findings")
    findings = index(f["findings"], "id")
    b = load_bench(paths["baseline"])
    require(
        f["run_id"] == review["run_id"] == b["environment"]["run_id"], "run mismatch"
    )
    require(
        p["project"]["revision"] == (b["environment"]["revision"] or "unknown"),
        "revision mismatch",
    )
    for row in findings.values():
        safe(row["file"])
        require(row["line_start"] <= row["line_end"], "invalid line range")
        require(set(row["benchmark_ids"]) <= {b["id"]}, "missing finding benchmark")
    tasks = index(p["tasks"], "id")
    graph = TopologicalSorter()
    for key, t in tasks.items():
        for name in t["scope"]["files"]:
            safe(name)
        require(set(t["depends_on"]) <= tasks.keys(), "missing dependency")
        graph.add(key, *t["depends_on"])
        require(set(t["finding_ids"]) <= findings.keys(), "unknown finding")
        require(t["verification"]["benchmark_ids"] == [b["id"]], "unknown benchmark")
        used = set()
        for c in t["acceptance_criteria"]:
            name = c["metric"]
            require(name in index(b["metrics"], "name"), "metric absent from baseline")
            op = c["operator"]
            require(
                (op in ("increase_at_least_percent", "decrease_at_most_percent"))
                == (name == "throughput"),
                "wrong metric direction",
            )
            require(
                not op.startswith("decrease") or c["value"] <= 100, "invalid percentage"
            )
            require("at_least" not in op or c["value"] > 0, "empty gain target")
            pair = (name, c["statistic"])
            require(pair not in used, "conflicting criteria")
            used.add(pair)
    return p, b, list(graph.static_order())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan")
    _, _, order = load_plan(p.parse_args().plan)
    print("Valid. Dependency order:", *order)


if __name__ == "__main__":
    cli(main)
