# Shortened from Data-Prospector/output.py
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
        if data_gaps[:1] in ("-", "*"):
            # Split on list markers at the start of a line or after a sentence end
            fragments = re.split(r"(?:^|\n|(?<=[.;]))\s*[-*]\s+", data_gaps)
            items = [f.strip() for f in fragments if f and f.strip()]
            lines.append("- **Additional data that would help:**")
            for item in items:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- **Additional data that would help:** {data_gaps}")
    lines.append("")
    return lines
