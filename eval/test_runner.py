"""Checks of the runner using small scripts written by us, not by a model."""

import os
import socket
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tool_mode
from fetch_data import DATA_DIR
from runner import HERE, run_one, run_task

TABLE = "'| Filename | Number of cells |\\n|---|---|\\n| x.tif | 7 |'"


class Runner(unittest.TestCase):
    def run_code(self, code, order="channels_last", timeout=120):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "script.py"
            script.write_text(code, encoding="utf-8")
            return run_one(script, DATA_DIR / "003003-10.tif", order, Path(tmp) / "out", timeout)

    def test_display_without_import(self):
        record = self.run_code("import pandas as pd\ndisplay(pd.DataFrame({'Number of cells': [7]}))")
        self.assertEqual((record["count"], record["count_source"]), (7, "html"), record)

    def test_table_on_last_line(self):
        record = self.run_code(f"from IPython.display import Markdown\nMarkdown({TABLE})")
        self.assertEqual((record["count"], record["count_source"]), (7, "markdown"), record)

    def test_channel_orders(self):
        for order, shape in (("channels_last", (501, 667, 4)), ("channels_first", (4, 501, 667))):
            record = self.run_code(f"assert img.shape == {shape}\nassert filename == '003003-10.tif'", order)
            self.assertEqual(record["status"], "ok", record)

    def test_figures(self):
        code = (
            "%matplotlib inline\nimport matplotlib.pyplot as plt\n"
            "plt.imshow(img[..., 0]); plt.show()\nplt.figure(); plt.plot([1, 2])"
        )
        record = self.run_code(code)
        self.assertEqual((record["status"], record["n_figures"]), ("ok", 2), record)

    def test_error(self):
        record = self.run_code("print('Number of cells: 5')\n1 / 0")
        self.assertEqual((record["status"], record["count"]), ("error", None), record)
        self.assertIn("ZeroDivisionError", record["error"])
        self.assertIn("1 / 0", record["traceback"])  # the line at fault

    def test_syntax_error(self):
        record = self.run_code("x = (")
        self.assertEqual(record["status"], "error", record)
        self.assertIn("SyntaxError", record["traceback"])

    def test_timeout(self):
        self.assertEqual(self.run_code("while True: pass", timeout=30)["status"], "timeout")

    def test_cannot_see_or_change_project_files(self):
        here = Path(__file__).resolve().parent
        secret = here / "results" / "sandbox_test_secret.txt"
        secret.parent.mkdir(exist_ok=True)
        secret.write_text("secret")
        try:
            record = self.run_code(
                "import os\n"
                f"assert not os.path.exists({str(secret)!r})\n"
                f"assert not os.path.exists({str(Path.home())!r})\n"
                "try:\n    open(os.path.join(os.sys.prefix, 'x'), 'w')\n"
                "except OSError:\n    pass\n"
                "else:\n    raise AssertionError('environment is writable')"
            )
            self.assertEqual(record["status"], "ok", record)
            # A link to a real file must not be copied out as its contents
            with tempfile.TemporaryDirectory() as tmp:
                script = Path(tmp) / "script.py"
                script.write_text(f"import os\nos.symlink({str(secret)!r}, '_out/link.txt')")
                out = Path(tmp) / "out"
                record = run_one(script, DATA_DIR / "003003-10.tif", "channels_last", out, 120)
                self.assertEqual(record["status"], "ok", record)
                self.assertFalse((out / "link.txt").exists())
        finally:
            secret.unlink()

    def test_no_network(self):
        with socket.create_server(("127.0.0.1", 0)) as server:
            port = server.getsockname()[1]
            socket.create_connection(("127.0.0.1", port), 5).close()  # reachable from outside
            record = self.run_code(
                f"import socket\nsocket.create_connection(('127.0.0.1', {port}), 5)"
            )
        self.assertEqual(record["status"], "error", record)
        self.assertIn("refused", record["error"])

    def test_api_keys_are_not_passed_on(self):
        os.environ["FAKE_API_KEY"] = "secret"
        try:
            record = self.run_code("import os\nassert 'FAKE_API_KEY' not in os.environ")
        finally:
            del os.environ["FAKE_API_KEY"]
        self.assertEqual(record["status"], "ok", record)

    def test_tasks_run_in_the_sandbox(self):
        cases = {
            ".sh": ("array_ranges", (HERE / "tasks/array_ranges/reference.sh").read_text(), "ok"),
            ".py": ("sacct", "while True: pass", "timeout"),
        }
        for suffix, (task, code, want) in cases.items():
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / f"reply{suffix}"
                path.write_text(code)
                record = run_task(path, HERE / "tasks" / task, Path(tmp) / "out", timeout=20)
            self.assertEqual(record["status"], want, record)
            if want == "ok":
                self.assertEqual({c["status"] for c in record["checks"].values()}, {"pass"}, record)


class OwnRuns(unittest.TestCase):
    """The runs a model can ask for with --tools."""

    PYTHON = {"name": "sacct", "task": "tasks/sacct"}
    BASH = {"name": "array_ranges", "task": "tasks/array_ranges", "language": "bash"}
    CELLS = {"name": "specific", "prompt_file": "prompts/specific.md"}

    def test_sandbox_check(self):
        tool_mode.check_sandbox([self.PYTHON, self.BASH, self.CELLS])

    def test_scripts_cannot_see_the_checks(self):
        code = (
            "import os\n"
            f"assert not os.path.exists({str(HERE)!r} + '/tasks')\n"
            "print(sorted(os.listdir('/work')), 'FAKE_API_KEY' in os.environ)"
        )
        with mock.patch.dict(os.environ, FAKE_API_KEY="secret"):
            result = tool_mode.run_code(code, self.PYTHON)
        self.assertEqual(result, ("ok", "['script.py'] False"))

    def test_bash(self):
        status, text = tool_mode.run_code("echo hi; ls /work; exit 3", self.BASH)
        self.assertEqual((status, text), ("error", "hi\nscript.sh\nExit code: 3"))

    def test_cells(self):
        code = f"from IPython.display import Markdown\nprint(img.shape, filename)\nMarkdown({TABLE})"
        status, text = tool_mode.run_code(code, self.CELLS)
        self.assertEqual(status, "ok", text)
        self.assertIn("(501, 667, 4) 003003-10.tif", text)
        self.assertIn("| x.tif | 7 |", text)
        status, text = tool_mode.run_code("1 / 0", self.CELLS)
        self.assertEqual(status, "error")
        self.assertIn("ZeroDivisionError", text)

    def test_timeouts_keep_the_output(self):
        with mock.patch.object(tool_mode, "RUN_TIMEOUT", 10):
            status, text = tool_mode.run_code("print('start')\nwhile True: pass", self.PYTHON)
        self.assertEqual(status, "timeout")
        self.assertEqual(text, "start\nStopped after 10 seconds.")


if __name__ == "__main__":
    unittest.main()
