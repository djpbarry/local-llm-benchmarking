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
        if data_gaps.startswith("- ") or data_gaps.startswith("* "):
            items = _parse_list(data_gaps)
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines


def _parse_list(text):
    """Split a list string into individual items, each without its marker."""
    # A marker (- or * followed by space) starts a new item when it is
    # at the start of a line, or follows ". " or "; ".
    pattern = r'(?:(?<=\n)|(?<=\. )|(?<=; ))[-*] '
    positions = [0]
    for m in re.finditer(pattern, text):
        positions.append(m.start())

    items = []
    for i, start in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(text)
        item = text[start:end]
        if item.startswith("- ") or item.startswith("* "):
            item = item[2:]
        items.append(item.strip())
    return items
