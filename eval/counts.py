"""Find the reported cell count in a script's captured output."""

import ast
import re
from html.parser import HTMLParser

# Tried in order, so "Number of cells" beats a vaguer "Cell" heading
HEADINGS = [
    re.compile(r"(number|no\.?|num|#|count|total)\W*(of\W*)?(cells?|nuclei|objects?)\b", re.I),
    re.compile(r"\b(cells?|nuclei|nucleus|objects?)\W*(count|number)|\bn_?(cells|nuclei)\b", re.I),
    re.compile(r"\b(cells?|nuclei|count)\b", re.I),
]
IN_TEXT = re.compile(
    r"\b(?:cells?|nuclei|objects?|count)\b[^\d\n]{0,40}?(\d+)|(\d+)\s+(?:cells?|nuclei|objects?)\b",
    re.I,
)


def to_count(text):
    """'**23**', '23.0', '1,234' and 'np.int64(23)' are counts; '23.4' is not."""
    text = re.sub(r"np\.\w+\((.*?)\)", r"\1", text)
    match = re.search(r"-?\d[\d,]*(?:\.\d+)?", text)
    if not match:
        return None
    value = float(match.group().replace(",", ""))
    return int(value) if value.is_integer() else None


class _HTMLTables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.in_cell = [], False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.tables[-1].append([])
        elif tag in ("td", "th") and self.tables and self.tables[-1]:
            self.tables[-1][-1].append("")
            self.in_cell = True

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self.in_cell = False

    def handle_data(self, data):
        if self.in_cell:
            self.tables[-1][-1][-1] += data.strip()


def html_tables(text):
    parser = _HTMLTables()
    parser.feed(text)
    return parser.tables


def markdown_tables(text):
    tables, current = [], []
    for line in text.splitlines() + [""]:
        if "|" in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-*:?", c) for c in cells):
                current.append(cells)
        elif current:
            tables.append(current)
            current = []
    return tables


def count_in_table(table):
    if len(table) < 2:
        return None
    header, rows = table[0], table[1:]
    for pattern in HEADINGS:
        for i, heading in enumerate(header):
            if pattern.search(heading):
                for row in rows:
                    if i < len(row) and (count := to_count(row[i])) is not None:
                        return count
        for row in table:  # one "label | value" pair per row
            if len(row) == 2 and pattern.search(row[0]):
                if (count := to_count(row[1])) is not None:
                    return count
    return None


def output_texts(stdout, displays):
    """Everything the script printed or displayed, except HTML."""
    texts = [stdout]
    for data in displays:
        plain = data.get("text/plain", "")
        if plain[:1] in "'\"" and plain:  # a displayed string, shown with its quotes
            try:
                plain = str(ast.literal_eval(plain))
            except (ValueError, SyntaxError):
                pass
        texts += [data.get("text/markdown", ""), plain]
    return texts


def filename_in_table(stdout, displays, filename):
    """True if any cell of any table contains the image's filename."""
    texts = output_texts(stdout, displays)
    tables = [table for text in texts for table in markdown_tables(text)]
    for text in [data.get("text/html", "") for data in displays] + texts:
        tables += html_tables(text)
    return any(filename in cell for table in tables for row in table for cell in row)


def extract_count(stdout, displays):
    """Return (count, source). A source of 'text' is a guess and worth checking."""
    texts = output_texts(stdout, displays)
    for text in texts:
        for table in markdown_tables(text):
            if (count := count_in_table(table)) is not None:
                return count, "markdown"
    for text in [data.get("text/html", "") for data in displays] + texts:
        for table in html_tables(text):
            if (count := count_in_table(table)) is not None:
                return count, "html"
    for text in texts:
        matches = IN_TEXT.findall(text)
        if matches:
            return int(matches[-1][0] or matches[-1][1]), "text"
    return None, None
