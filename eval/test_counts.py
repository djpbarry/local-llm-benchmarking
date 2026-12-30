import unittest

from counts import extract_count, filename_in_table

TABLE = (
    "| Input filename | Thresholding value | Number of cells | Notes |\n"
    "|---|:---:|---|---|\n"
    "| 003003-10.tif | 41.50 | 23 | min area 50 px |"
)


class ExtractCount(unittest.TestCase):
    def check(self, expected, stdout="", **data):
        displays = [{f"text/{k}": v for k, v in data.items()}] if data else []
        self.assertEqual(extract_count(stdout, displays), expected)

    def test_printed_markdown(self):
        self.check((23, "markdown"), "Threshold: 41.5\n" + TABLE)

    def test_displayed_markdown(self):
        self.check((23, "markdown"), markdown=TABLE, plain="<IPython.core.display.Markdown object>")

    def test_displayed_string(self):
        self.check((23, "markdown"), plain=repr(TABLE))

    def test_html_table(self):
        html = (
            "<table><thead><tr><th></th><th>Input filename</th><th>Number of cells</th></tr></thead>"
            "<tbody><tr><th>0</th><td>003003-10.tif</td><td>24</td></tr></tbody></table>"
        )
        self.check((24, "html"), html=html, plain="<Styler at 0x7f12>")

    def test_label_value_rows(self):
        self.check((23, "markdown"), "| Field | Value |\n|---|---|\n| Number of cells | **23** |")

    def test_numpy_and_float_values(self):
        for value in ("np.int64(23)", "23.0"):
            self.check((23, "markdown"), TABLE.replace("| 23 |", f"| {value} |"))

    def test_loose_text(self):
        self.check((23, "text"), "Number of cells: 23")
        self.check((23, "text"), "Found 23 nuclei")

    def test_nothing(self):
        self.check((None, None), "done")

    def test_filename_in_table(self):
        name = "003003-10.tif"
        html = f"<table><tr><th>File</th></tr><tr><td>{name}</td></tr></table>"
        self.assertTrue(filename_in_table(TABLE, [], name))
        self.assertTrue(filename_in_table("", [{"text/plain": repr(TABLE)}], name))
        self.assertTrue(filename_in_table("", [{"text/html": html}], name))
        self.assertFalse(filename_in_table(TABLE.replace(name, "sample.tif"), [], name))
        self.assertFalse(filename_in_table(f"Loaded {name}", [], name))


if __name__ == "__main__":
    unittest.main()
