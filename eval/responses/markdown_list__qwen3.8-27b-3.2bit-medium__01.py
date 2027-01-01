import re


def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""
    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
    if data_gaps and not data_gaps.lower().startswith("none"):
        if data_gaps[:2] in ('- ', '* '):
            # A new item starts with "- " or "* " that is either at the
            # start of the string / a line, or immediately after "." or ";"
            # plus a space.
            pattern = r'(?:^|(?<=\n)|(?<=[.;] ))[-*] '
            matches = list(re.finditer(pattern, data_gaps))
            items = []
            for i, m in enumerate(matches):
                start = m.end()
                end = matches[i + 1].start() if i + 1 < len(matches) else len(data_gaps)
                item = data_gaps[start:end].strip()
                if item:
                    items.append(item)
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
