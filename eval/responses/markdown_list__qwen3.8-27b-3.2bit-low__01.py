import re


def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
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
    """Split a list string (with - or * markers) into individual item texts."""
    positions = [0]
    for match in re.finditer(r'[-*] ', text):
        pos = match.start()
        if pos == 0:
            continue
        # A new item starts if the marker is at the start of a line,
        # or follows a '.' or ';' and a space.
        if text[pos - 1] == '\n':
            positions.append(pos)
        elif pos >= 2 and text[pos - 2] in '.;' and text[pos - 1] == ' ':
            positions.append(pos)

    items = []
    for i, start in enumerate(positions):
        end = positions[i + 1] if i + 1 < len(positions) else len(text)
        item_text = text[start + 2:end].rstrip()
        items.append(item_text)
    return items
