"""Collect the overlays into one HTML file, for a person to judge by eye.

Run after evaluate.py. The page has the images built in, so it can be copied
anywhere and opened in a browser.
"""

import argparse
import base64
import html
import io
import json
from pathlib import Path

from PIL import Image

RESULTS = Path(__file__).resolve().parent / "results"
STYLE = """
body { font: 15px sans-serif; margin: 24px; background: #fff; color: #222; }
section { border-top: 1px solid #bbb; padding: 12px 0; }
h2 { font-size: 17px; margin: 0 0 8px; }
.runs { display: flex; flex-wrap: wrap; gap: 20px; }
figure { margin: 0; max-width: 720px; }
figcaption { margin-bottom: 4px; overflow-wrap: anywhere; }
img { max-width: 100%; border: 1px solid #ddd; display: block; margin-bottom: 6px; }
.bad { color: #b00020; font-weight: bold; }
"""


def embed(path, width=720):
    with Image.open(path, formats=["PNG"]) as image:
        # Flatten onto white, as a notebook would show it
        image = image.convert("RGBA")
        flat = Image.new("RGB", image.size, "white")
        flat.paste(image, mask=image.getchannel("A"))
    flat.thumbnail((width, width * 2))
    buffer = io.BytesIO()
    flat.save(buffer, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def run_html(record, folder):
    caption = f"Image {html.escape(record['image'][-2:])}: "
    if record["status"] == "ok":
        caption += f"count {record['count']}"
        if record.get("filename_ok") is False:
            caption += ' <span class="bad">wrong or missing filename</span>'
    else:
        caption += f'<span class="bad">{html.escape(record["status"])}</span> '
        caption += html.escape((record["error"] or "")[:300])
    body = ""
    for path in sorted(folder.glob("figure_*.png"))[:4]:
        try:
            body += f'<img src="{embed(path)}" alt="overlay">'
        except Exception as exc:  # noqa: BLE001 - a script may have written a bad file
            body += f'<p class="bad">{html.escape(path.name)} could not be read: {html.escape(str(exc))}</p>'
    return f"<figure><figcaption>{caption}</figcaption>{body or '<p>No figure</p>'}</figure>"


def build(results_dir, images, order="channels_last"):
    """Return HTML with one section per reply."""
    lines = (results_dir / "runs.jsonl").read_text(encoding="utf-8").splitlines()
    replies = {}
    for record in map(json.loads, lines):
        if record["order"] == order and (images is None or record["image"][-2:] in images):
            replies.setdefault(record["response"], []).append(record)
    return "".join(
        f"<section><h2>{html.escape(name)}</h2><div class='runs'>"
        + "".join(
            run_html(r, results_dir / name / f"{r['image']}_{order}") for r in records
        )
        + "</div></section>"
        for name, records in replies.items()
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--images", nargs="+", default=["10", "16"],
        help="last two digits of the images to show, or 'all' (default: 10 16)",
    )
    args = parser.parse_args()
    images = None if args.images == ["all"] else set(args.images)

    parts = []
    for folder, title in (("models", "Local models"), ("baseline", "Cloud baselines")):
        if (RESULTS / folder / "runs.jsonl").exists():
            parts.append(f"<h1>{title}</h1>" + build(RESULTS / folder, images))
    if not parts:
        raise SystemExit("no results found; run 'pixi run evaluate' first")
    out = RESULTS / "contact_sheet.html"
    out.write_text(
        "<!DOCTYPE html><html lang='en'><meta charset='utf-8'><title>Overlay contact sheet</title>"
        f"<style>{STYLE}</style><body>{''.join(parts)}</body></html>",
        encoding="utf-8",
    )
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
