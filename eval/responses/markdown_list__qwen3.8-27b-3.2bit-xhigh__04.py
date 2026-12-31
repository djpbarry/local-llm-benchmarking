def gallery_entry(angle):
    """Return the Markdown lines that describe one finding."""

    def is_list(text):
        return len(text) >= 2 and text[0] in "-*" and text[1] == " "

    def list_items(text):
        n = len(text)

        def is_marker(i):
            if text[i] not in "-*" or i + 1 >= n or text[i + 1] != " ":
                return False
            if i == 0:
                return True
            if text[i - 1] == "\n":
                return True
            return (
                i >= 2
                and text[i - 1] == " "
                and text[i - 2] in ".;"
            )

        starts = [i for i in range(n) if is_marker(i)]
        if not starts or starts[0] != 0:
            return []

        items = []
        prev = 0
        for start in starts:
            item = text[prev:start].strip()
            if item:
                items.append(item)
            prev = start + 2

        item = text[prev:].strip()
        if item:
            items.append(item)
        return items

    lines = [f"### {angle.get('id', '?')}", ""]
    if angle.get("hypothesis"):
        lines.append(f"- **Hypothesis:** {angle['hypothesis']}")
    if angle.get("soundness_caveat"):
        lines.append(f"- **Caveat:** {angle['soundness_caveat']}")
    data_gaps = (angle.get("data_gaps") or "").strip()
    # "None" means that no more data would help, so there is nothing to show
    if data_gaps and not data_gaps.lower().startswith("none"):
        items = list_items(data_gaps) if is_list(data_gaps) else []
        if items:
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
