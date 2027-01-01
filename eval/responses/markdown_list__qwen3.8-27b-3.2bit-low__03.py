def _is_list(data_gaps):
    """Check if data_gaps starts with a list marker."""
    return data_gaps[:2] in ("- ", "* ")


def _split_list_items(data_gaps):
    """Split a list string into individual item texts (marker removed)."""
    s = data_gaps
    n = len(s)
    starts = [0]
    for i in range(1, n):
        if s[i] in ('-', '*') and i + 1 < n and s[i + 1] == ' ':
            # Marker at the start of a line
            if s[i - 1] == '\n':
                starts.append(i)
            # Marker follows a '.' or ';' and a space
            elif i >= 2 and s[i - 1] == ' ' and s[i - 2] in ('.', ';'):
                starts.append(i)

    items = []
    for idx, start in enumerate(starts):
        end = starts[idx + 1] if idx + 1 < len(starts) else n
        text = s[start:end].strip()
        # Remove the leading marker
        if text and text[0] in ('-', '*') and len(text) > 1 and text[1] == ' ':
            text = text[2:]
        if text:
            items.append(text)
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
        if _is_list(data_gaps):
            lines.append("- **Additional data that would help:**")
            for item in _split_list_items(data_gaps):
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
