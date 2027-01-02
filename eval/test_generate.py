import contextlib
import io
import json
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import generate
import speed_test
import tool_check
import tool_mode
from evaluate import print_costs
from generate import HERE, extract_code, request_reply


class ExtractCode(unittest.TestCase):
    def test_longest_python_block(self):
        text = "Hi\n```python\nx = 1\ny = 2\n```\nUsage:\n```python\nx\n```\n```\na longer output block\n```\n"
        self.assertEqual(extract_code(text), ("x = 1\ny = 2", 3))

    def test_untagged_block(self):
        self.assertEqual(extract_code("```\nx = 1\n```"), ("x = 1", 1))

    def test_plain_code(self):
        self.assertEqual(extract_code("x = 1\n"), ("x = 1", 0))

    def test_cut_off_or_missing_code(self):
        self.assertEqual(extract_code("```python\nx = 1\n"), (None, 0))
        self.assertEqual(extract_code("I cannot do that."), (None, 0))
        self.assertEqual(extract_code(""), (None, 0))


class Request(unittest.TestCase):
    def test_request_and_record(self):
        seen = {}

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen["path"] = self.path
                seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                reply = {
                    "choices": [{
                        "message": {"content": "```python\nx = 1\n```", "reasoning": "hmm"},
                        "finish_reason": "stop",
                    }],
                    "usage": {"completion_tokens": 5},
                }
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            threading.Thread(target=server.handle_request, daemon=True).start()
            model = {
                "id": "m", "model": "org/m", "quantisation": "none", "reasoning": "low",
                "base_url": f"http://127.0.0.1:{server.server_port}/v1", "timeout": 10,
                "concurrency": 1, "seeded": True, "params": {"temperature": 0.5},
            }
            record = request_reply(model, {"name": "s", "prompt_file": "prompts/specific.md"}, 3)
        self.assertEqual(seen["path"], "/v1/chat/completions")
        self.assertEqual((seen["body"]["seed"], seen["body"]["temperature"]), (3, 0.5))
        self.assertEqual((record["code"], record["finish_reason"]), ("x = 1", "stop"))
        self.assertEqual(record["message"]["reasoning"], "hmm")


class LayoutPrompt(unittest.TestCase):
    def test_only_one_line_is_added(self):
        clarified, layout = (
            (HERE / "prompts" / f"{name}.md").read_text(encoding="utf-8").strip().splitlines()
            for name in ("clarified", "layout")
        )
        self.assertEqual(layout[:-1], clarified)
        self.assertIn("(501, 667, 4)", layout[-1])


class ToolCheck(unittest.TestCase):
    """The tool call check, against made-up replies."""

    def try_with(self, arguments, answer="It is 48213.", reads_reasoning=True):
        sent = []

        def fake_ask(model, body):
            sent.append(body)
            if len(body["messages"]) == 1:
                call = {"id": "c1", "type": "function",
                        "function": {"name": "run_code", "arguments": arguments}}
                message = {"content": None, "reasoning": "hmm", "tool_calls": [call] if arguments else []}
            else:
                message = {"content": answer}
            seen = reads_reasoning and any(m.get("reasoning_content") for m in body["messages"])
            return {"message": message, "finish_reason": "stop",
                    "usage": {"prompt_tokens": 20 if seen else 10}}

        with mock.patch.object(tool_check, "ask", fake_ask):
            return tool_check.try_once({"model": "m"}, 1), sent

    def test_everything_works(self):
        found, sent = self.try_with(json.dumps({"code": tool_check.CODE + "\n"}))
        self.assertEqual(
            found, {"called": True, "code": True, "answered": True, "reasoning": True, "note": ""}
        )
        self.assertEqual([m["role"] for m in sent[1]["messages"]], ["user", "assistant", "tool"])
        self.assertEqual(sent[1]["messages"][2]["tool_call_id"], "c1")

    def test_problems_are_reported(self):
        good = json.dumps({"code": tool_check.CODE})
        self.assertIn("0 calls", self.try_with(None)[0]["note"])
        self.assertIn("bad arguments", self.try_with("{oops")[0]["note"])
        self.assertFalse(self.try_with(json.dumps({"code": "print(1)"}))[0]["code"])
        self.assertFalse(self.try_with(good, answer="I do not know")[0]["answered"])
        self.assertFalse(self.try_with(good, reads_reasoning=False)[0]["reasoning"])


class ToolMode(unittest.TestCase):
    """Letting the model run its own code, with made-up replies and no sandbox."""

    MODEL = {
        "id": "m", "model": "org/m", "quantisation": "none", "reasoning": "low", "concurrency": 2,
        "seeded": True, "params": {"max_tokens": 1000, "temperature": 0.5},
        "base_url": "http://127.0.0.1:1/v1",
    }
    TASK = {"name": "sacct", "task": "tasks/sacct"}

    def converse(self, *replies, run=lambda code, scenario: ("ok", f"ran {code}")):
        """Each reply is the final text, or a list of the arguments of its tool calls."""
        sent, replies = [], list(replies)

        def fake_ask(model, body, language):
            sent.append(json.loads(json.dumps(body)))
            reply = replies.pop(0) if len(replies) > 1 else replies[0]
            message = {"content": reply, "reasoning": "hmm"}
            if isinstance(reply, list):
                message = {"content": "```python\ntrial = 1\n```", "reasoning": "hmm", "tool_calls": [
                    {"id": f"c{len(sent)}_{i}", "type": "function",
                     "function": {"name": "run_code", "arguments": a}}
                    for i, a in enumerate(reply)
                ]}
            code, blocks = extract_code(message["content"], language)
            return {
                "message": message, "finish_reason": "stop", "seconds": 1.0, "server": None,
                "usage": {"completion_tokens": 100}, "code": code, "n_code_blocks": blocks,
            }

        with (
            mock.patch.object(tool_mode, "ask", fake_ask),
            mock.patch.object(tool_mode, "run_code", run),
        ):
            return tool_mode.request_reply(self.MODEL, self.TASK, 3), sent

    def test_conversation(self):
        record, sent = self.converse(
            [json.dumps({"code": "a"}), json.dumps({"code": "b"})], "```python\nfinal = 1\n```"
        )
        self.assertEqual((record["code"], record["model_id"]), ("final = 1", "m-tools"))
        self.assertEqual((record["n_runs"], record["finish_reason"]), (2, "stop"))
        self.assertEqual(record["usage"]["completion_tokens"], 200)
        self.assertEqual([r["sent"] for r in record["steps"][0]["runs"]], ["ran a", "ran b"])
        self.assertTrue(sent[0]["messages"][0]["content"].endswith(tool_mode.ADDED_LINE))
        self.assertEqual((sent[0]["seed"], sent[0]["max_tokens"], sent[1]["max_tokens"]), (3, 1000, 900))
        _, earlier, first, second = sent[1]["messages"]
        self.assertEqual(earlier["reasoning_content"], "hmm")
        self.assertEqual([c["id"] for c in earlier["tool_calls"]], ["c1_0", "c1_1"])
        self.assertEqual((first["tool_call_id"], second["content"]), ("c1_0", "ran b"))

    def test_run_limit(self):
        record, sent = self.converse([json.dumps({"code": "a"})])  # never answers
        self.assertEqual(record["n_runs"], tool_mode.MAX_RUNS)
        self.assertEqual(len(sent), tool_mode.MAX_RUNS + tool_mode.MAX_IGNORED + 1)
        self.assertEqual(sent[-1]["messages"][-1]["content"], tool_mode.NO_RUNS_LEFT)
        self.assertEqual((record["code"], record["finish_reason"]), (None, "kept calling the tool"))

    def test_token_limit(self):
        with mock.patch.dict(self.MODEL, params={"max_tokens": 250}):
            record, sent = self.converse([json.dumps({"code": "a"})])
        self.assertEqual([b["max_tokens"] for b in sent], [250, 150, 50])
        self.assertEqual((record["code"], record["finish_reason"]), (None, "length"))

    def test_bad_arguments(self):
        for bad in ("{oops", "[]", '{"code": 5}', "{}"):
            record, sent = self.converse([bad], "```python\nfinal = 1\n```", run=self.fail)
            self.assertEqual(sent[1]["messages"][-1]["content"], tool_mode.BAD_CALL)
            self.assertEqual(sent[1]["messages"][1]["tool_calls"][0]["function"]["arguments"], "{}")
            self.assertEqual(record["code"], "final = 1")

    def test_what_the_model_is_sent(self):
        def output(**changes):
            return {"error": None, "traceback": None, "figure_error": None, "stdout": "",
                    "stderr": "", "displays": [], "n_figures": 0} | changes

        def cell(status="ok", **changes):
            def fake_run_one(script, image, order, out, timeout):
                out.mkdir()
                (out / "output.json").write_text(json.dumps(output(**changes)))
                return {"status": status, "error": None, "count": 7}

            with mock.patch.object(tool_mode, "run_one", fake_run_one):
                return tool_mode.run_cell("x")[1]

        self.assertIn("showed nothing", cell())
        text = cell(stdout="hi", n_figures=2, displays=[
            {"text/markdown": "| a |", "text/plain": "<IPython.core.display.Markdown object>"},
            {"text/html": "<b>h</b>", "text/plain": "<IPython.core.display.HTML object>"},
            {"text/html": "<table>", "text/plain": "frame"},
        ])
        self.assertEqual(text, "hi\n| a |\n<b>h</b>\nframe\nFigures shown: 2")
        text = cell("error", error="E: x", traceback=f"{sys.prefix}/lib\nE: x")
        self.assertEqual(text, "/env/lib\nE: x")
        self.assertLess(len(cell(stdout="x" * 50000)), tool_mode.MAX_OUTPUT + 20)
        tool_mode.tidy("\ud800").encode("utf-8")  # must be possible to save

    def test_scripts(self):
        """Our own scripts, run by the real harness but without the sandbox."""
        def unsandboxed(workdir, args, log_path, timeout, harness):
            self.assertEqual([p.name for p in workdir.iterdir()], ["script.py"])
            with open(log_path, "wb") as log:
                return subprocess.run(
                    [sys.executable, str(HERE / harness), str(workdir)],
                    stdout=log, stderr=subprocess.STDOUT, timeout=60,
                ).returncode

        with mock.patch.object(tool_mode, "run_sandboxed", unsandboxed):
            self.assertEqual(tool_mode.run_script("print('hi')", ".py"), ("ok", "hi"))
            self.assertIn("printed nothing", tool_mode.run_script("x = 1", ".py")[1])
            status, text = tool_mode.run_script("print('before')\n1 / 0", ".py")
        self.assertEqual(status, "error")
        for part in ("before", "ZeroDivisionError", "Exit code: 1"):
            self.assertIn(part, text)

    def test_command_and_report(self):
        config = {"models": [self.MODEL], "scenarios": [self.TASK]}
        made = {
            "scenario": "sacct", "model_id": "m-tools", "code": "x = 1", "seconds": 12.0,
            "usage": {"completion_tokens": 50}, "finish_reason": "stop", "n_runs": 2,
        }
        printed = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(generate, "RESPONSES_DIR", Path(tmp)),
            mock.patch.object(generate, "load_config", lambda: config),
            mock.patch.object(generate, "wrong_server", lambda model: None),
            mock.patch("fetch_data.main"),
            mock.patch.object(tool_mode, "check_sandbox") as checked,
            mock.patch.object(tool_mode, "request_reply", lambda m, s, r: made),
            mock.patch.object(sys, "argv", ["generate.py", "--tools", "--repeats", "1"]),
            contextlib.redirect_stdout(printed),
        ):
            generate.main()
            names = sorted(p.name for p in Path(tmp).iterdir())
            print_costs([made | {"name": "a"}, made | {"name": "a__retry", "seconds": 99}])
        checked.assert_called_once()
        self.assertEqual(names, ["sacct__m-tools__01.json", "sacct__m-tools__01.py"])
        self.assertIn("2 runs", printed.getvalue())
        self.assertEqual(printed.getvalue().splitlines()[-1].split(), ["m-tools", "sacct", "1", "12", "50", "2.0"])


class Speed(unittest.TestCase):
    """The speed test, against a stand-in server with 2 slots and 0.2 s per request."""

    def run_main(self, *arguments, base_url=None):
        bodies, slots = [], threading.Semaphore(2)

        class Handler(BaseHTTPRequestHandler):
            def send(self, reply):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            def do_GET(self):
                self.send({"total_slots": 2, "data": [{"id": "org/m"}]})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                bodies.append(body)
                with slots:
                    time.sleep(0.2)
                self.send({"usage": {"completion_tokens": min(body["max_tokens"], 100)}})

            def log_message(self, *args):
                pass

        with (
            tempfile.TemporaryDirectory() as tmp,
            ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server,
        ):
            threading.Thread(target=server.serve_forever, daemon=True).start()
            (Path(tmp) / "prompts").mkdir()
            (Path(tmp) / "prompts" / "specific.md").write_text("question")
            config = {"scenarios": [], "models": [{
                "id": "m", "model": "org/m", "quantisation": "none", "timeout": 10,
                "base_url": base_url or f"http://127.0.0.1:{server.server_port}/v1",
                "params": {"temperature": 0.5, "max_tokens": 9999},
            }]}
            printed = io.StringIO()
            with (
                mock.patch.object(speed_test, "HERE", Path(tmp)),
                mock.patch.object(speed_test, "load_config", lambda: config),
                mock.patch.object(sys, "argv", ["speed_test.py", "--model", "m", *arguments]),
                contextlib.redirect_stdout(printed), contextlib.redirect_stderr(printed),
            ):
                try:
                    speed_test.main()
                finally:
                    server.shutdown()
            saved = json.loads(next((Path(tmp) / "results" / "speed").glob("*.json")).read_text())
        return bodies, saved, printed.getvalue()

    def test_levels(self):
        bodies, saved, printed = self.run_main("--at-once", "1", "2", "4", "--tokens", "100")
        self.assertEqual(len(bodies), 1 + 1 + 2 + 4)  # the first is a warm-up
        self.assertEqual(len({b["messages"][0]["content"] for b in bodies}), 8)  # all different
        for body in bodies[1:]:
            self.assertEqual((body["max_tokens"], body["ignore_eos"]), (100, True))
            self.assertEqual(body["temperature"], 0.5)
        one, two, four = saved["levels"]
        self.assertEqual((saved["slots"], four["at_once"], four["tokens"]), (2, 4, [100] * 4))
        self.assertLess(one["each"], 501)  # 100 tokens in at least 0.2 s
        self.assertGreater(two["total"], one["total"] * 1.3)  # 2 slots do twice the work
        self.assertLess(four["each"], two["each"] * 0.9)  # 4 requests have to queue
        self.assertEqual(printed.count("had to queue"), 1)
        self.assertNotIn("do not trust", printed)

    def test_short_replies_are_flagged(self):
        _, _, printed = self.run_main("--at-once", "1", "--tokens", "200")
        self.assertIn("do not trust", printed)

    def test_cloud_models_are_refused(self):
        with self.assertRaises(SystemExit):
            self.run_main(base_url="https://api.example.com/v1")


if __name__ == "__main__":
    unittest.main()
