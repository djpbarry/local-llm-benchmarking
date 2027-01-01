import re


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
        if re.match(r'^[-*] ', data_gaps):
            # A new item starts at a marker (- or * + space) that is
            # at the start of a line, or follows a '.' or ';' and a space.
            item_starts = [
                m.start()
                for m in re.finditer(
                    r'(?:^|(?<=\n)|(?<=[.;] ))[-*] ', data_gaps
                )
            ]
            items = []
            for i, start in enumerate(item_starts):
                end = (
                    item_starts[i + 1]
                    if i + 1 < len(item_starts)
                    else len(data_gaps)
                )
                item_text = data_gaps[start + 2 : end].strip()
                if item_text:
                    items.append(item_text)
            if items:
                lines.append("- **Additional data that would help:**")
                for item in items:
                    lines.append(f"  - {item}")
            else:
                lines.append(
                    f"- **Additional data that would help:** {data_gaps}"
                )
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
