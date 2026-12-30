"""Run every saved reply on every image and show the counts next to the baselines."""

import json

from fetch_data import BLOBS, DATA_DIR
from generate import RESPONSES_DIR
from runner import HERE, run_all


def cell(record):
    if record["status"] != "ok":
        return record["status"]
    return "none" if record["count"] is None else str(record["count"])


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
        print(f"{name:<45}{counts}{same:>7}{silent:>8}")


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
    print("The corrected prompt says channels are last, so do not hold those two against it.\n")
    print(f"{'reply':<45}" + "".join(f"{s[-2:]:>8}" for s in stems) + f"{'same':>7}{'silent':>8}")
    print_rows(records, with_code, stems)
    baseline = results / "baseline" / "runs.jsonl"
    if baseline.exists():
        print("\nCloud baselines (one reply each, NOT ground truth)")
        old = [json.loads(line) for line in baseline.read_text().splitlines()]
        print_rows(old, list(dict.fromkeys(r["response"] for r in old)), stems)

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
