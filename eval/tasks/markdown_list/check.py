HEAD = "- **Additional data that would help:**"


def same(solution, data_gaps, want):
    lines = solution.gallery_entry({"id": "a1", "hypothesis": "H", "data_gaps": data_gaps})
    got = [line.rstrip() for line in "\n".join(lines).strip().splitlines()]
    want = ["### a1", "", "- **Hypothesis:** H"] + want
    assert got == want, f"{data_gaps!r} gave {got}, not {want}"


def check_one_line(solution):
    same(solution, "- Raw image tiles. - Cell boundaries; - A second sample.",
         [HEAD, "  - Raw image tiles.", "  - Cell boundaries;", "  - A second sample."])


def check_separate_lines(solution):
    same(solution, "- Raw image tiles\n- Cell boundaries\n- A second sample",
         [HEAD, "  - Raw image tiles", "  - Cell boundaries", "  - A second sample"])


def check_stars(solution):
    same(solution, "* Raw image tiles.\n* Cell boundaries.",
         [HEAD, "  - Raw image tiles.", "  - Cell boundaries."])


def check_single_item(solution):
    same(solution, "- Raw image tiles", [HEAD, "  - Raw image tiles"])


def check_dash_inside_item(solution):
    same(solution, "- Whole-cell outlines - not just nuclei. - A second sample.",
         [HEAD, "  - Whole-cell outlines - not just nuclei.", "  - A second sample."])


def check_sentence_is_unchanged(solution):
    text = "A second sample - ideally from another donor. - Or a repeat."
    same(solution, text, [f"{HEAD} {text}"])


def check_nothing_to_show(solution):
    for text in (None, "", "None needed."):
        same(solution, text, [])


def check_other_fields(solution):
    got = solution.gallery_entry({"soundness_caveat": "- C. - D."})
    assert got == ["### ?", "", "- **Caveat:** - C. - D.", ""], f"gave {got}"
