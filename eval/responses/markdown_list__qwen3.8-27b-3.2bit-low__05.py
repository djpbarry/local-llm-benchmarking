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
        if re.match(r'^[-*] ', data_gaps):
            items = _parse_list_items(data_gaps)
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines


def _parse_list_items(text):
    """Split a list string into items at valid markers."""
    item_starts = []
    for match in re.finditer(r'[-*] ', text):
        pos = match.start()
        if pos == 0:
            item_starts.append(pos)
        elif text[pos - 1] == '\n':
            item_starts.append(pos)
        elif pos >= 2 and text[pos - 2:pos] in ('. ', '; '):
            item_starts.append(pos)

    items = []
    for i, start in enumerate(item_starts):
        end = item_starts[i + 1] if i + 1 < len(item_starts) else len(text)
        items.append(text[start:end].rstrip()[2:])

    return items
