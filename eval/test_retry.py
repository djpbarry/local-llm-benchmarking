import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

import generate
import retry
from evaluate import retry_summary


class ErrorText(unittest.TestCase):
    def test_paths_are_removed(self):
        text = retry.error_text({"traceback": f"File {sys.prefix}/lib/x.py\nValueError: bad\n"})
        self.assertEqual(text, "File /env/lib/x.py\nValueError: bad")

    def test_long_errors_keep_both_ends(self):
        text = retry.error_text({"traceback": "START" + "x" * 50000 + "END"})
        self.assertLess(len(text), retry.MAX_ERROR + 20)
        self.assertTrue(text.startswith("START") and text.endswith("END"))

    def test_timeout_has_no_traceback(self):
        record = {"status": "timeout", "error": "stopped after 180s"}
        self.assertEqual(retry.error_text(record), "stopped after 180s")


class Main(unittest.TestCase):
    def test_only_failed_scripts_are_retried(self):
        seen = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"data": [{"id": "org/m"}]}')

            def do_POST(self):
                seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                reply = {
                    "choices": [{
                        "message": {"content": "```python\nfixed = 1\n```"}, "finish_reason": "stop",
                    }],
                    "usage": {"completion_tokens": 5},
                }
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            def log_message(self, *args):
                pass

        def fake_run_all(scripts, images, results_dir, orders):
            return [
                {"response": p.stem, "status": "error", "error": "E", "traceback": "Trace {x}"}
                if "bad" in p.stem else {"response": p.stem, "status": "ok", "error": None}
                for p in scripts
            ]

        first = {
            "scenario": "s", "model_id": "m", "repeat": 3, "quantisation": "none",
            "reasoning": "low", "code": "x", "usage": {"completion_tokens": 9},
            "request": {
                "model": "org/m", "seed": 3, "temperature": 0.5,
                "messages": [{"role": "user", "content": "question"}],
            },
            "message": {"role": "assistant", "content": "answer", "reasoning": "private"},
        }
        with (
            tempfile.TemporaryDirectory() as tmp,
            HTTPServer(("127.0.0.1", 0), Handler) as server,
        ):
            folder = Path(tmp)
            for name in ("bad", "good"):
                (folder / f"{name}.json").write_text(json.dumps(first))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            config = {
                "models": [{
                    "id": "m", "model": "org/m", "base_url": f"http://127.0.0.1:{server.server_port}/v1",
                    "timeout": 10, "concurrency": 2,
                }],
                "scenarios": [{"name": "s"}],
            }
            with (
                mock.patch.object(generate, "RESPONSES_DIR", folder),
                mock.patch.object(retry, "RESPONSES_DIR", folder),
                mock.patch.object(retry, "load_config", lambda: config),
                mock.patch.object(retry, "run_all", fake_run_all),
                mock.patch.object(sys, "argv", ["retry.py"]),
            ):
                retry.main()
                saved = json.loads((folder / "bad__retry.json").read_text())
                self.assertEqual((folder / "bad__retry.py").read_text(), "fixed = 1\n")
                self.assertFalse((folder / "good__retry.json").exists())
                self.assertTrue((folder / "bad.json").exists())
                other = config["models"][0] | {"model": "org/other"}
                self.assertIn("not org/other", generate.wrong_server(other))
                self.assertEqual(generate.request_all(other, [("wrong", self.fail)]), 1)
                self.assertFalse((folder / "wrong.json").exists())
                retry.main()  # "bad" already has a retry, so nothing is sent
                generate.save_reply("bad", first)  # a new reply makes the retry out of date
                self.assertFalse((folder / "bad__retry.json").exists())
                self.assertFalse((folder / "bad__retry.py").exists())
            server.shutdown()

        self.assertEqual(len(seen), 1)
        self.assertEqual((seen[0]["seed"], seen[0]["temperature"]), (3, 0.5))
        roles = [m["role"] for m in seen[0]["messages"]]
        self.assertEqual(roles, ["user", "assistant", "user"])
        self.assertEqual(seen[0]["messages"][1]["content"], "answer")
        self.assertIn("Trace {x}", seen[0]["messages"][2]["content"])
        self.assertNotIn("private", json.dumps(seen[0]))
        self.assertEqual((saved["model_id"], saved["repeat"]), ("m", 3))
        self.assertEqual(saved["error_sent"], "Trace {x}")


class Summary(unittest.TestCase):
    def test_before_and_after(self):
        def reply(name, tokens):
            return {"name": name, "model_id": "m", "scenario": "s",
                    "usage": {"completion_tokens": tokens}}

        def run(name, count, order="channels_last"):
            return {"response": name, "order": order, "count": count}

        replies = [reply("a", 10), reply("b", 20), reply("b__retry", 30), reply("no_code", 30)]
        records = [
            run("a", 5), run("a", None, "channels_first"),
            run("b", 5), run("b", None), run("b__retry", 5), run("b__retry", 6),
        ]
        self.assertEqual(retry_summary(replies, records), [("m", "s", 3, 1, 2, 20, 30)])


if __name__ == "__main__":
    unittest.main()
