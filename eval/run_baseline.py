"""Re-run the saved cloud responses and compare the counts with CLAUDE.md.

This checks the runner. The expected counts are NOT ground truth.
"""

import sys
from pathlib import Path

from fetch_data import BLOBS, DATA_DIR
from runner import HERE, run_all

EXPECTED = {
    "claude-haiku-5-5": [22, 21, 20, 30, 32, 29, 22, 9, 23, 36],
    "claude-opus-5-5": [22, 21, 20, 30, 32, 29, 22, 9, 23, 36],
    "claude-sonnet-5-5": [23, 21, 20, 31, 32, 30, 22, 10, 24, 38],
    "deepseek-v4-pro": [23, 21, 20, 31, 33, 30, 22, 10, 23, 38],
    "deepseek-flash": [24, 23, 21, 34, 36, 34, 33, 12, 25, 41],
    "codestral-2508": [24, 23, 21, 34, 36, 34, 33, 12, 25, 41],
    "mistral-small-2603": [24, 23, 21, 34, 36, 34, 33, 12, 25, 41],
    "mistral-large-4": [3, 5, 8, 13, 230, 8, 14, 2, 6, 8],
}


def main():
    images = [DATA_DIR / name for name in BLOBS]
    responses = [HERE / "baseline_responses" / f"specific_{model}.py" for model in EXPECTED]
    results_dir = HERE / "results" / "baseline"
    records = run_all(responses, images, results_dir)
    found = {(r["response"], r["image"], r["order"]): r for r in records}

    def cell(record):
        if record["status"] != "ok":
            return record["status"]
        return "none" if record["count"] is None else str(record["count"])

    mismatches = 0
    for order in ("channels_last", "channels_first"):
        print(f"\n{order}")
        print(f"{'model':<20}" + "".join(f"{i.stem[-2:]:>8}" for i in images))
        for model, expected in EXPECTED.items():
            row = [cell(found[f"specific_{model}", i.stem, order]) for i in images]
            if order == "channels_last":
                bad = [got != str(want) for got, want in zip(row, expected)]
                mismatches += sum(bad)
                row = [got + "*" if b else got for got, b in zip(row, bad)]
            print(f"{model:<20}" + "".join(f"{value:>8}" for value in row))

    guessed = sum(r["count_source"] == "text" for r in records)
    print(f"\nCounts guessed from loose text instead of a table: {guessed}")
    print(f"Details: {Path(results_dir)}")
    if mismatches:
        print(f"MISMATCH: {mismatches} of 80 channels_last counts (*) differ from CLAUDE.md")
        sys.exit(1)
    print("MATCH: all 80 channels_last counts agree with CLAUDE.md")


if __name__ == "__main__":
    main()
