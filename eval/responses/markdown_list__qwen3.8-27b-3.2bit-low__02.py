def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
    if data_gaps and not data_gaps.lower().startswith("none"):
        if len(data_gaps) > 1 and data_gaps[0] in "-*" and data_gaps[1] == " ":
            items = _split_list_items(data_gaps)
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines


def _split_list_items(text):
    """Split a list string into individual item texts (markers removed)."""
    positions = []
    for i in range(len(text)):
        if text[i] in "-*" and i + 1 < len(text) and text[i + 1] == " ":
            if (
                i == 0
                or text[i - 1] == "\n"
                or (i >= 2 and text[i - 1] == " " and text[i - 2] in ".;")
            ):
                positions.append(i)
    items = []
    for idx, pos in enumerate(positions):
        end = positions[idx + 1] if idx + 1 < len(positions) else len(text)
        items.append(text[pos + 2 : end].strip())
    return items
