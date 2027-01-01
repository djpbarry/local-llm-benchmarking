def _is_list(text):
    """Check whether data_gaps text looks like a Markdown list."""
    return text.startswith("- ") or text.startswith("* ")


def _split_list_items(text):
    """Split a one- or multi-line Markdown list into its item texts."""
    # Find every position that begins a list item.
    markers = []
    for i in range(len(text) - 1):
        if text[i] in ("-", "*") and text[i + 1] == " ":
            if i == 0 or text[i - 1] == "\n":
                markers.append(i)
            elif i >= 2 and text[i - 1] == " " and text[i - 2] in ".;":
                markers.append(i)

    # Slice the text between consecutive markers.
    items = []
    for j, pos in enumerate(markers):
        start = pos + 2          # skip the marker and the following space
        end = markers[j + 1] if j + 1 < len(markers) else len(text)
        items.append(text[start:end].strip())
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
            items = _split_list_items(data_gaps)
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
