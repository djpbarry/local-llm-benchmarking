"""Run every saved reply on every image and show the counts next to the baselines."""

import json
import re

from fetch_data import BLOBS, DATA_DIR
from generate import RESPONSES_DIR
from runner import HERE, run_all


def cell(record):
    if record["status"] != "ok":
        return record["status"]
    return "none" if record["count"] is None else str(record["count"])


def error_summary(records):
    """One line per distinct problem. Errors that differ only in numbers are merged."""
    groups = {}
    for r in records:
        if r["status"] != "ok":
            message = " ".join((r["error"] or "").split())
            key = (r["response"], r["order"], r["status"], re.sub(r"\d+", "#", message))
            groups.setdefault(key, []).append(message)
    return [
        f"{response} [{order}] {status} on {len(messages)} images: {messages[0][:300]}"
        for (response, order, status, _), messages in groups.items()
    ]


def print_rows(records, names, stems):
    found = {(r["response"], r["image"], r["order"]): r for r in records}
    for name in names:
        last = [found[name, s, "channels_last"] for s in stems]
        first = [found[name, s, "channels_first"] for s in stems]
        same = sum(cell(a) == cell(b) for a, b in zip(last, first) if a["count"] is not None)
        silent = sum(
            b["status"] == "ok" and cell(a) != cell(b)
            for a, b in zip(last, first) if a["count"] is not None
        )
        counts = "".join(f"{cell(r):>8}" for r in last)
        # Results saved before this check was added have no "filename_ok"
        checks = [r["filename_ok"] for r in last if r.get("filename_ok") is not None]
        named = f"{sum(checks)}/{len(checks)}" if checks else "-"
        print(f"{name:<45}{counts}{same:>7}{silent:>8}{named:>8}")


def main():
    replies = [
        json.loads(p.read_text(encoding="utf-8")) | {"name": p.stem}
        for p in sorted(RESPONSES_DIR.glob("*.json"))
    ]
    if not replies:
        raise SystemExit("no replies found; run 'pixi run generate' first")
    with_code = [r["name"] for r in replies if r["code"]]
    images = [DATA_DIR / name for name in BLOBS]
    stems = [i.stem for i in images]
    results = HERE / "results"
    records = run_all([RESPONSES_DIR / f"{n}.py" for n in with_code], images, results / "models")

    print("\nCounts per image with channels last. With channels first: 'same' is how many of the")
    print("10 counts were unchanged, 'silent' how many changed or vanished without an error.")
    print("The corrected prompt says channels are last, so do not hold those two against it.")
    print("'file' is how many successful channels-last runs put the right filename in the table.\n")
    print(f"{'reply':<45}" + "".join(f"{s[-2:]:>8}" for s in stems) + f"{'same':>7}{'silent':>8}{'file':>8}")
    print_rows(records, with_code, stems)
    baseline = results / "baseline" / "runs.jsonl"
    if baseline.exists():
        print("\nCloud baselines (one reply each, NOT ground truth)")
        old = [json.loads(line) for line in baseline.read_text().splitlines()]
        print_rows(old, list(dict.fromkeys(r["response"] for r in old)), stems)

    problems = error_summary(records)
    if problems:
        print("\nProblems")
        print("\n".join(problems))
    for reply in replies:
        if not reply["code"]:
            print(f"NO CODE: {reply['name']} (finish: {reply['finish_reason']})")
        elif reply["finish_reason"] != "stop":
            print(f"CHECK: {reply['name']} finished with '{reply['finish_reason']}'")
    guessed = sum(r["count_source"] == "text" for r in records)
    print(f"\nCounts guessed from loose text instead of a table: {guessed}")
    print("Accuracy is not scored: that needs the manual counts.")


if __name__ == "__main__":
    main()
