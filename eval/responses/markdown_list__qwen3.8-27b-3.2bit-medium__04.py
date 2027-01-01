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
        if data_gaps[:2] in ("- ", "* "):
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
    n = len(text)
    # Find every position where a new item marker begins.
    starts = [0]
    for i in range(1, n):
        if text[i] in "-*" and i + 1 < n and text[i + 1] == " ":
            # A new item starts when the marker is at the beginning of a line
            # or follows a "." or ";" + space.
            if text[i - 1] == "\n":
                starts.append(i)
            elif i >= 2 and text[i - 2] in ".;" and text[i - 1] == " ":
                starts.append(i)

    items = []
    for idx in range(len(starts)):
        start = starts[idx]
        end = starts[idx + 1] if idx + 1 < len(starts) else n
        item = text[start:end].strip()
        # Remove the leading marker ("- " or "* ").
        if item[:2] in ("- ", "* "):
            item = item[2:]
        item = item.strip()
        if item:
            items.append(item)
    return items
