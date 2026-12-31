def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()

    def _marker_starts_item(text, pos):
        if pos == 0:
            return True

        line_start = text.rfind("\n", 0, pos)
        if line_start != -1 and text[line_start + 1:pos].strip() == "":
            return True

        if pos > 0 and text[pos - 1].isspace():
            scan = pos - 1
            while scan > 0 and text[scan - 1].isspace():
                scan -= 1
            if scan > 0 and text[scan - 1] in ".;":
                return True

        return False

    def _data_gaps_items(text):
        if len(text) < 2 or text[0] not in "-*" or text[1] != " ":
            return None

        positions = []
        for pos, char in enumerate(text):
            if (
                char in "-*"
                and pos + 1 < len(text)
                and text[pos + 1] == " "
                and _marker_starts_item(text, pos)
            ):
                positions.append(pos)

        if not positions or positions[0] != 0:
            return None

        items = []
        for i, start in enumerate(positions):
            end = positions[i + 1] if i + 1 < len(positions) else len(text)
            item = text[start + 2:end].strip()
            if item:
                items.append(item)
        return items

    # "None" means that no more data would help, so there is nothing to show
    if data_gaps and not data_gaps.lower().startswith("none"):
        items = _data_gaps_items(data_gaps)
        if items is None:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
        else:
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")

    lines.append("")
    return lines
