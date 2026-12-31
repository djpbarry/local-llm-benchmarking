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
        if len(data_gaps) >= 2 and data_gaps[0] in "-*" and data_gaps[1] == " ":
            items = []
            start = 2
            n = len(data_gaps)

            def is_item_start(pos):
                if pos + 1 >= n or data_gaps[pos] not in "-*" or data_gaps[pos + 1] != " ":
                    return False
                if pos == 0 or data_gaps[pos - 1] == "\n":
                    return True
                return (
                    pos >= 2
                    and data_gaps[pos - 1] == " "
                    and data_gaps[pos - 2] in ".;"
                )

            i = 2
            while i < n:
                if is_item_start(i):
                    item = data_gaps[start:i].strip()
                    if item:
                        items.append(item)
                    start = i + 2
                i += 1

            item = data_gaps[start:].strip()
            if item:
                items.append(item)

            if items:
                lines.append("- **Additional data that would help:**")
                lines.extend(f"  - {item}" for item in items)
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")

    lines.append("")
    return lines
