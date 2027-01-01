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
        items = _split_data_gaps(data_gaps)
        if items is None:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
        else:
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
    lines.append("")
    return lines


def _split_data_gaps(text):
    """Return a list of items if *text* is a list, otherwise None.

    A list is detected when the text starts with ``- `` or ``* ``.
    Within a list a new item begins at a marker that is either at the
    start of a line or that follows ``. `` or ``; ``.
    """
    if not (text.startswith("- ") or text.startswith("* ")):
        return None

    # Collect every position where a valid marker starts.
    marker_positions = []
    i = 0
    n = len(text)
    while i < n - 1:
        if text[i] in ("-", "*") and text[i + 1] == " ":
            if i == 0:
                marker_positions.append(i)
            elif text[i - 1] == "\n":
                marker_positions.append(i)
            elif i >= 2 and text[i - 2 : i] in (". ", "; "):
                marker_positions.append(i)
        i += 1

    if not marker_positions:
        return None

    # Slice out each item's text (marker excluded, trailing whitespace stripped).
    items = []
    for idx, pos in enumerate(marker_positions):
        start = pos + 2
        end = marker_positions[idx + 1] if idx + 1 < len(marker_positions) else n
        items.append(text[start:end].rstrip())

    return items
