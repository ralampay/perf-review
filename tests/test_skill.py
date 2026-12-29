import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/perf-review"
S = SKILL / "scripts"
REPORTS = ROOT / "examples/reports"
sys.path[:0] = [str(S), str(ROOT / "evals")]
from benchmark import metric, summarize
from compare import compare, difference, gate
from report import median_interval
from score import score
from validate_plan import load_bench, load_plan, safe


class TestCommands(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def invoke(self, script, *args, code=0):
        r = subprocess.run(
            [sys.executable, S / (script + ".py"), *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env=dict(os.environ, SECRET="never-persist-this"),
            timeout=60,
        )
        self.assertEqual(r.returncode, code, r.stderr)
        self.assertNotIn("never-persist-this", r.stdout + r.stderr)
        return r.stdout

    def bench(self, body, *args, code=0):
        return self.invoke(
            "benchmark",
            "--workload",
            "unit",
            "--warmups",
            "1",
            "--iterations",
            "2",
            *args,
            "--",
            sys.executable,
            "-c",
            body,
            code=code,
        )

    def test_help(self):
        for path in S.glob("*.py"):
            self.assertIn("usage", self.invoke(path.stem, "--help"))

    def test_launch(self):
        run = self.invoke("environment", "--init").strip()
        env = Path(run) / "environment.json"
        body = 'import os;open("log","a").write(os.environ["PERF_SIZE"]+os.environ["PERF_SEED"]); print(os.environ["SECRET"])'
        b = json.loads(
            self.bench(
                body, "--environment", env, "--size", "3", "--seed", "4", "--items"
            )
        )
        self.assertEqual((self.root / "log").read_text(), "343434")
        self.assertEqual(
            b["environment"]["run_id"],
            json.loads((self.root / env).read_text())["run_id"],
        )
        self.assertEqual(len(b["metrics"][0]["raw"]), 2)
        self.assertEqual(b["metrics"][-1]["name"], "throughput")
        self.assertGreater(b["metrics"][0]["value"], 0)

    def test_driver_metrics(self):
        body = 'import json,os;json.dump({"query_count":2,"p99_latency_ms":20,"request_count":10}, open(os.environ["PERF_METRICS_FILE"],"w"))'
        raw = self.bench(
            body,
            "--collect",
            "query_count:events:batch",
            "--collect",
            "p99_latency_ms:nearest:request",
            "--output",
            "sample.json",
        )
        self.assertEqual(raw, "")
        metrics = load_bench(self.root / "sample.json")["metrics"]
        self.assertEqual(metrics[-2]["raw"], [2, 2])
        self.assertEqual(metrics[-1]["status"], "unavailable")
        self.bench("pass", "--collect", "allocation_count:probe:batch", code=1)

    def test_failed(self):
        self.bench("exit(2)", "--output", "failed.json", code=1)
        self.assertFalse((self.root / "failed.json").exists())

    def test_timeout(self):
        self.bench("import time; time.sleep(5)", "--timeout", "0.1", code=1)

    def test_exclusive(self):
        self.bench("pass", "--output", "new/base.json")
        base = self.root / "new/base.json"
        before = base.read_bytes()
        self.bench("pass", "--output", "new/base.json", code=2)
        self.assertEqual(before, base.read_bytes())

    def test_metadata(self):
        (self.root / "bad").write_text('{"runtime":"password=never-persist-this"}')
        self.invoke("environment", "--metadata", "bad", code=1)
        env = json.loads(self.invoke("environment"))
        self.assertTrue(env["os"])
        self.assertIn("dirty", env)

    def test_reports(self):
        report = self.invoke("report", "benchmark", REPORTS / "baseline.json")
        self.assertIn("wall_time_ms", report)
        report = self.invoke("report", "comparison", REPORTS / "comparison.json")
        self.assertIn("OPT-001", report)
        self.assertIn("inconclusive", report)
        raw = self.invoke(
            "compare",
            REPORTS / "baseline.json",
            REPORTS / "optimized.json",
            "--plan",
            REPORTS / "PLAN.yaml",
            "--task",
            "OPT-001",
            "--tests",
            "passed",
            code=4,
        )
        self.assertEqual(
            json.loads(raw), json.loads((REPORTS / "comparison.json").read_text())
        )

    def test_fixtures(self):
        for path in ("examples/python/test_workload.py", "evals/fixtures/pipeline.py"):
            subprocess.run([sys.executable, ROOT / path], cwd=self.root, check=True)
        subprocess.run(
            [sys.executable, ROOT / "evals/rubrics/oracle.py"],
            env=dict(os.environ, PYTHONPATH=str(ROOT / "evals/fixtures")),
            check=True,
            cwd=self.root,
        )

    @unittest.skipUnless(shutil.which("g++"), "g++ absent")
    def test_cpp(self):
        subprocess.run(
            ["g++", "-O2", ROOT / "examples/cpp/main.cpp", "-o", "example"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            [self.root / ("example.exe" if os.name == "nt" else "example")],
            cwd=self.root,
            check=True,
        )

    @unittest.skipUnless(shutil.which("ruby"), "ruby absent")
    def test_ruby(self):
        subprocess.run(
            ["ruby", ROOT / "examples/ruby/main.rb"], cwd=self.root, check=True
        )


class TestEvidence(unittest.TestCase):
    def test_summary(self):
        self.assertEqual(
            summarize([1, 2, 3]),
            dict(mean=2, median=2, minimum=1, maximum=3, stdev=1, cv=0.5),
        )
        self.assertIsNone(summarize([1])["stdev"])
        self.assertIsNone(summarize([]))
        self.assertEqual(median_interval(range(10)), "[1, 8]")

    def diff(self, a, b, n="wall_time_ms"):
        return difference(metric(n, a, "test", "unit"), metric(n, b, "test", "unit"), n)

    def test_directions(self):
        self.assertEqual(self.diff([100] * 10, [80] * 10)["improvement_percent"], 20)
        self.assertEqual(
            self.diff([100] * 10, [120] * 10, "throughput")["improvement_percent"], 20
        )
        self.assertEqual(self.diff([100] * 10, [120] * 10)["status"], "regressed")

    def test_gates(self):
        criterion = dict(operator="decrease_at_least_percent", value=20)
        self.assertEqual(gate(self.diff([100] * 10, [80] * 10), criterion), "pass")
        self.assertEqual(gate(self.diff([100] * 10, [81] * 10), criterion), "fail")
        self.assertEqual(
            gate(self.diff([100] * 10, [79, 81] * 5), criterion), "inconclusive"
        )

    def test_missing(self):
        self.assertIsNone(self.diff([0] * 10, [1] * 10)["change_percent"])
        self.assertEqual(self.diff([], [1])["status"], "unavailable")
        self.assertEqual(self.diff([1], [2])["status"], "inconclusive")
        self.assertEqual(self.diff([1, 100] * 5, [2] * 10)["status"], "unstable")
        self.assertEqual(self.diff([99, 101] * 5, [100] * 10)["status"], "inconclusive")

    def test_compare(self):
        b = load_bench(REPORTS / "baseline.json")
        c = copy.deepcopy(b)
        c["metrics"].pop()
        self.assertIn("unavailable", [m["status"] for m in compare(b, c)["metrics"]])
        c["config"]["seed"] += 1
        with self.assertRaises(ValueError):
            compare(b, c)

    def test_scoring(self):
        trial = json.loads((ROOT / "evals/results/trial.json").read_text())
        t = score(dict(trial, matched=["process"], false_alarms=["choose"]))
        self.assertEqual(t["precision"], 0.5)
        self.assertEqual(t["recall"], 1 / 3)
        self.assertEqual(t["f1"], 0.4)
        self.assertEqual(t["false_positive_rate"], 0.5)
        self.assertIsNone(t["total_tokens"])

    def test_metadata(self):
        data = (SKILL / "SKILL.md").read_text(encoding="utf8")
        meta = yaml.safe_load(data.split("---", 2)[1])
        self.assertEqual(meta["name"], SKILL.name)
        self.assertTrue(0 < len(meta["description"]) <= 1024)
        self.assertLess(len(data.splitlines()), 300)
        for file in (SKILL / "schemas").glob("*.json"):
            Draft202012Validator.check_schema(json.loads(file.read_text()))


class TestPlans(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "bundle/PLAN.yaml"
        shutil.copytree(REPORTS, self.path.parent)
        self.plan = yaml.safe_load(self.path.read_text())
        self.task = self.plan["tasks"][0]

    def invalid(self):
        self.path.write_text(yaml.safe_dump(self.plan))
        with self.assertRaises(ValueError):
            load_plan(self.path)

    def test_valid(self):
        self.assertEqual(load_plan(self.path)[2], ["OPT-001"])

    def test_missing(self):
        del self.task["title"]
        self.invalid()

    def test_duplicate(self):
        self.plan["tasks"].append(copy.deepcopy(self.task))
        self.invalid()

    def test_cycle(self):
        self.plan["tasks"].append(dict(self.task, id="OPT-002", depends_on=["OPT-001"]))
        self.task["depends_on"] = ["OPT-002"]
        self.invalid()

    def test_task_status(self):
        a = load_bench(REPORTS / "baseline.json")
        task = dict(self.task, acceptance_criteria=self.task["acceptance_criteria"][:1])
        b = load_bench(REPORTS / "optimized.json")
        for tests, status in [
            ("passed", "accepted"),
            ("failed", "rejected"),
            ("unknown", "blocked"),
        ]:
            self.assertEqual(compare(a, b, [task], tests)["tasks"][0]["status"], status)

    def test_dependency(self):
        self.task["depends_on"] = ["OPT-099"]
        self.invalid()

    def test_findings(self):
        self.task["finding_ids"] = ["PERF-009"]
        self.invalid()

    def test_benchmark(self):
        self.task["verification"]["benchmark_ids"] = ["BENCH-003"]
        self.invalid()

    def test_target(self):
        criterion = self.task["acceptance_criteria"][0]
        for k, v in [
            ("metric", "foo"),
            ("operator", "increase_at_least_percent"),
            ("value", 101),
            ("value", -1),
            ("value", True),
        ]:
            old = criterion[k]
            criterion[k] = v
            self.invalid()
            criterion[k] = old

    def test_path(self):
        for x in ("../etc", "/tmp/file", "C:\\test", "a/../b", "./foo"):
            with self.assertRaises(ValueError):
                safe(x)
        self.plan["review"]["baseline"] = "missing.json"
        self.invalid()

    def test_duplicate_yaml(self):
        self.path.write_text(self.path.read_text() + '\nschema_version: "1.0"\n')
        with self.assertRaises(ValueError):
            load_plan(self.path)
