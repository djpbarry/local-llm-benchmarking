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


def _is_list(text):
    """Return True if text starts with a list marker (- or * followed by a space)."""
    return len(text) >= 2 and text[0] in ("-", "*") and text[1] == " "


def _split_list_items(text):
    """Split a list string into individual item texts (without markers)."""
    # Find every position where a new item begins.
    # A new item starts at a marker (- or * followed by space) that is
    #   • at the start of a line (preceded by '\n'), or
    #   • preceded by '.' or ';' and a space.
    item_starts = [0]
    for i in range(1, len(text)):
        if text[i] in ("-", "*") and i + 1 < len(text) and text[i + 1] == " ":
            if text[i - 1] == "\n":
                item_starts.append(i)
            elif i >= 2 and text[i - 2] in (".", ";") and text[i - 1] == " ":
                item_starts.append(i)

    items = []
    for idx in range(len(item_starts)):
        start = item_starts[idx]
        end = item_starts[idx + 1] if idx + 1 < len(item_starts) else len(text)
        item_text = text[start:end].strip()
        # Remove the leading marker
        if item_text and item_text[0] in ("-", "*") and len(item_text) > 1 and item_text[1] == " ":
            item_text = item_text[2:]
        items.append(item_text)
    return items
