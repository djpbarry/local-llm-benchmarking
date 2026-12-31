def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    def is_list_marker(text, pos):
        if pos + 1 >= len(text) or text[pos + 1] != " ":
            return False
        if pos == 0 or text[pos - 1] in "\r\n":
            return True
        if pos >= 2 and text[pos - 1] == " ":
            k = pos - 2
            while k >= 0 and text[k] == " ":
                k -= 1
            if k >= 0 and text[k] in ".;":
                return True
        return False

    def split_data_gaps_list(text):
        positions = [0]
        for i in range(1, len(text)):
            if text[i] in "-*" and is_list_marker(text, i):
                positions.append(i)

        items = []
        for idx, pos in enumerate(positions):
            start = pos + 2
            end = positions[idx + 1] if idx + 1 < len(positions) else len(text)
            item = text[start:end].strip()
            if item:
                items.append(item)
        return items

    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
    if data_gaps and not data_gaps.lower().startswith("none"):
        if data_gaps.startswith("- ") or data_gaps.startswith("* "):
            items = split_data_gaps_list(data_gaps)
            if items:
                lines.append("- **Additional data that would help:**")
                for item in items:
                    lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
