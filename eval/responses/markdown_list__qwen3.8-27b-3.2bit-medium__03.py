import re


def _split_list_items(text):
    """Split a list string into individual items based on marker positions."""
    positions = []
    for m in re.finditer(r'[-*] ', text):
        pos = m.start()
        if pos == 0:
            positions.append(pos)
        elif text[pos - 1] == '\n':
            positions.append(pos)
        elif pos >= 2 and text[pos - 2:pos] in ('. ', '; '):
            positions.append(pos)

    if not positions:
        return [text.strip()]

    items = []
    for i, pos in enumerate(positions):
        start = pos + 2  # skip the marker
        end = positions[i + 1] if i + 1 < len(positions) else len(text)
        item = text[start:end].strip()
        if item:
            items.append(item)
    return items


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
        if re.match(r'[-*] ', data_gaps):
            items = _split_list_items(data_gaps)
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
