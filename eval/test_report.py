import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from contact_sheet import build
from evaluate import error_summary


def record(**changes):
    return {
        "response": "reply", "image": "003003-10", "order": "channels_last", "status": "ok",
        "error": None, "count": 7, "filename_ok": True,
    } | changes


class Report(unittest.TestCase):
    def test_similar_errors_are_merged(self):
        lines = error_summary([
            record(),
            record(status="error", error="IndexError: index 510"),
            record(status="error", error="IndexError: index 620"),
            record(status="error", error="NameError: x"),
        ])
        self.assertEqual(len(lines), 2)
        self.assertIn("on 2 images: IndexError: index 510", lines[0])

    def test_contact_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            results = Path(tmp)
            records = [
                record(filename_ok=False),
                record(image="003003-16", status="error", error="<b>bad</b>"),
                record(image="003003-17", count=99),
            ]
            (results / "runs.jsonl").write_text("\n".join(map(json.dumps, records)))
            good = results / "reply" / "003003-10_channels_last"
            broken = results / "reply" / "003003-16_channels_last"
            good.mkdir(parents=True)
            broken.mkdir()
            Image.new("RGBA", (900, 600), (255, 0, 0, 128)).save(good / "figure_1.png")
            (broken / "figure_1.png").write_text("not an image")
            page = build(results, {"10", "16"})
        self.assertEqual(page.count("data:image/jpeg"), 1)
        self.assertIn("wrong or missing filename", page)
        self.assertIn("could not be read", page)
        self.assertIn("&lt;b&gt;bad", page)
        self.assertNotIn("count 99", page)


if __name__ == "__main__":
    unittest.main()
