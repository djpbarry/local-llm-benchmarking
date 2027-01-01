import re


def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
    # "None" means that no more data would help, so there is nothing to show
    if data_gaps and not data_gaps.lower().startswith("none"):
        lines.extend(_format_data_gaps(data_gaps))
    lines.append("")
    return lines


def _format_data_gaps(text):
    """Format the data_gaps text, expanding lists into nested Markdown."""
    # Not a list if it doesn't start with a list marker
    if not (text.startswith("- ") or text.startswith("* ")):
        return [f"- **Additional data that would help:** {text}"]

    # A new item starts at a marker (- or * followed by a space) that is
    # either at the start of a line, or preceded by '.' or ';' and a space.
    marker = re.compile(r"(?:(?m)^|(?<=[.;] ))[-*] ")
    matches = list(marker.finditer(text))

    items = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        item = text[start:end].strip()
        if item:
            items.append(item)

    result = ["- **Additional data that would help:**"]
    for item in items:
        result.append(f"  - {item}")
    return result
