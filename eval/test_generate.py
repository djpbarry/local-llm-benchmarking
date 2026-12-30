import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from generate import extract_code, request_reply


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


if __name__ == "__main__":
    unittest.main()
