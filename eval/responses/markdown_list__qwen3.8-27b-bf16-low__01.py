def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
    if data_gaps and not data_gaps.lower().startswith("none"):
        lines.extend(_format_data_gaps(data_gaps))
    lines.append("")
    return lines


def _format_data_gaps(text):
    """Format the data_gaps text as Markdown lines."""
    items = _parse_list(text)
    if items is None:
        return [f"- **Additional data that would help:** {text}"]
    lines = ["- **Additional data that would help:**"]
    for item in items:
        lines.append(f"  - {item}")
    return lines


def _parse_list(text):
    """If text starts with a list marker, return the list of item texts.

    A marker is '-' or '*' followed by a space.  A marker is valid (i.e.
    starts a new item) if it is at the start of a line, or if it follows a
    '.' or ';' and a space.  Returns None if the text is not a list.
    """
    if not (text.startswith("- ") or text.startswith("* ")):
        return None

    # Collect positions of every valid marker.
    positions = []
    i = 0
    while i < len(text) - 1:
        if text[i] in ("-", "*") and text[i + 1] == " ":
            if i == 0:
                positions.append(i)
            elif text[i - 1] == "\n":
                positions.append(i)
            elif i >= 2 and text[i - 2] in (".", ";") and text[i - 1] == " ":
                positions.append(i)
        i += 1

    if not positions:
        return None

    # Slice out the text between consecutive markers.
    items = []
    for j, pos in enumerate(positions):
        start = pos + 2
        end = positions[j + 1] if j + 1 < len(positions) else len(text)
        item = text[start:end].strip()
        if item:
            items.append(item)

    return items if items else None
