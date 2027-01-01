import contextlib
import io
import json
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import speed_test
import tool_check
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
