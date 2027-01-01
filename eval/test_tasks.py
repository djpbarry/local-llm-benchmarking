"""Checks that every task's hidden checks accept good code and reject bad code.

These run our own reference code, not a model's, so they do not need the sandbox.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evaluate_tasks import outcome, summarise
from generate import SUFFIXES, extract_code, load_config, load_prompt
from runner import HERE, prepare_task

# Bugs that stop the code with an error. The others give wrong answers without one
CRASHES = {"delaunay"}
TASKS = [s for s in load_config()["scenarios"] if "task" in s]


def run_checks(solution, folder):
    """The same harness as the runner uses, without the sandbox."""
    with tempfile.TemporaryDirectory() as tmp:
        prepare_task(solution, folder, Path(tmp))
        subprocess.run([sys.executable, str(HERE / "task_harness.py"), tmp], check=True, timeout=120)
        return json.loads((Path(tmp) / "_out" / "output.json").read_text(encoding="utf-8"))


class Tasks(unittest.TestCase):
    def test_reference_passes_every_check(self):
        for task in TASKS:
            with self.subTest(task["name"]):
                folder = HERE / task["task"]
                suffix = SUFFIXES[task.get("language", "python")]
                output = run_checks(folder / f"reference{suffix}", folder)
                self.assertIsNone(output["error"])
                self.assertTrue(output["checks"])
                failed = {k: c for k, c in output["checks"].items() if c["status"] != "pass"}
                self.assertEqual(failed, {})

    def test_broken_code_fails_a_check(self):
        for path in sorted((HERE / "tasks").glob("*/broken.py")):
            with self.subTest(path.parent.name):
                output = run_checks(path, path.parent)
                self.assertIsNone(output["error"])
                statuses = {c["status"] for c in output["checks"].values()}
                fault = "error" if path.parent.name in CRASHES else "wrong"
                self.assertEqual(statuses, {"pass", fault})

    def test_prompts(self):
        for task in TASKS:
            with self.subTest(task["name"]):
                prompt = load_prompt(task)
                self.assertNotIn("{code}", prompt)
                self.assertNotIn("before commit", prompt)
                if (HERE / task["task"] / "broken.py").exists():
                    self.assertIn("def ", prompt)

    def test_bad_solutions(self):
        cases = {
            "import sys\nsys.exit()": "error",  # does not load
            "x = 1": "error",  # no such functions
            "def duration_s(t): return 90.0\ndef mem_mb(t): return None\n"
            "def req_mem_gb(t, n): return None": "silent",
        }
        with tempfile.TemporaryDirectory() as tmp:
            for code, want in cases.items():
                path = Path(tmp) / "reply.py"
                path.write_text(code)
                output = run_checks(path, HERE / "tasks" / "sacct")
                record = output | {"status": "error" if output["error"] else "ok"}
                self.assertEqual(outcome(record), want, output)


class Report(unittest.TestCase):
    def test_outcomes_and_summary(self):
        def record(name, *statuses, status="ok"):
            checks = {str(i): {"status": s} for i, s in enumerate(statuses)}
            return {"response": name, "status": status, "checks": checks}

        records = [
            record("a", "pass", "pass"), record("b", "pass", "wrong"),
            record("c", "wrong", "error"), record("d", status="timeout"),
        ]
        self.assertEqual([outcome(r) for r in records], ["solved", "silent", "error", "timeout"])
        replies = [{"name": n, "model_id": "m", "scenario": "t"} for n in "abcde"]
        self.assertEqual(summarise(replies, records), [("m", "t", 5, 1, 1, 1, 1, 1)])

    def test_bash_code_is_found(self):
        text = "```python\nlonger = 'python block'\n```\n```bash\nf() { :; }\n```"
        self.assertEqual(extract_code(text, "bash"), ("f() { :; }", 2))
        self.assertEqual(extract_code("plain words", "bash"), (None, 0))


if __name__ == "__main__":
    unittest.main()
