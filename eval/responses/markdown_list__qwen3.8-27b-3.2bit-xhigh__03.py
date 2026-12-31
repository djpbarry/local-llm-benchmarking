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
        if _is_bullet_list(data_gaps):
            items = _split_bullet_items(data_gaps)
            if items:
                lines.append("- **Additional data that would help:**")
                lines.extend(f"  - {item}" for item in items)
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines


def _is_bullet_list(text):
    """Return True if text starts with '- ' or '* '."""
    return len(text) >= 2 and text[0] in "-*" and text[1] == " "


def _split_bullet_items(text):
    """Split a stripped bullet-list string into the text of its items."""
    rest = text[2:]
    items = []
    start = 0

    while True:
        next_start = None

        for index in range(start, len(rest) - 1):
            if rest[index] not in "-*":
                continue
            if rest[index + 1] != " ":
                continue

            # A marker at the beginning of a line starts a new item.
            if index == 0 or rest[index - 1] in "\r\n":
                next_start = index
                break

            # A marker after ". " or "; " starts a new item.
            if rest[index - 1] == " ":
                punctuation_index = index - 1
                while punctuation_index > 0 and rest[punctuation_index - 1] == " ":
                    punctuation_index -= 1
                if punctuation_index > 0 and rest[punctuation_index - 1] in ".;":
                    next_start = index
                    break

        if next_start is None:
            item = rest[start:].strip()
            if item:
                items.append(item)
            break

        item = rest[start:next_start].strip()
        if item:
            items.append(item)
        start = next_start + 2

    return items
