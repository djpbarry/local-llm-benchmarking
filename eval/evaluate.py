"""Run every saved cell counting reply on every image, and show the counts beside the baselines.

Replies to other tasks are handled by evaluate_tasks.py.
"""

import json
import re
from statistics import mean, median

from fetch_data import BLOBS, DATA_DIR
from generate import RESPONSES_DIR, RETRY_SUFFIX, load_config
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
        print(f"{name:<48}{counts}{same:>7}{silent:>8}{named:>8}")


def retry_summary(replies, records):
    """Rows of (model, scenario, replies, ran first time, ran after retry, tokens, tokens).

    "Ran" means a count for every channels-last image. It says nothing about
    whether the counts are right. Tokens are the mean generated per reply,
    without and with the retries.
    """
    by_reply = {}
    for r in records:
        if r["order"] == "channels_last":
            by_reply.setdefault(r["response"], []).append(r["count"] is not None)
    ran = {name: all(counts) for name, counts in by_reply.items()}
    tokens = {r["name"]: (r["usage"] or {}).get("completion_tokens", 0) for r in replies}
    groups = {}
    for reply in replies:
        if not reply["name"].endswith(RETRY_SUFFIX):
            groups.setdefault((reply["model_id"], reply["scenario"]), []).append(reply["name"])
    return [
        (
            model, scenario, len(names),
            sum(ran.get(n, False) for n in names),
            sum(ran.get(n, False) or ran.get(n + RETRY_SUFFIX, False) for n in names),
            round(mean(tokens[n] for n in names)),
            round(mean(tokens[n] + tokens.get(n + RETRY_SUFFIX, 0) for n in names)),
        )
        for (model, scenario), names in sorted(groups.items())
    ]


def print_costs(replies):
    """Waiting time and tokens for each first reply, including any runs of its own code."""
    groups = {}
    for reply in replies:
        if not reply["name"].endswith(RETRY_SUFFIX):
            groups.setdefault((reply["model_id"], reply["scenario"]), []).append(reply)
    print("\nMedian wait and tokens per first reply. 'runs' is the mean number of times the model")
    print("ran its own code, for replies made with --tools. Waits include those runs.\n")
    print(f"{'model':<34}{'prompt':<16}{'replies':>8}{'wait (s)':>10}{'tokens':>9}{'runs':>7}")
    for (model, scenario), found in sorted(groups.items()):
        wait = median(r["seconds"] for r in found)
        tokens = median((r["usage"] or {}).get("completion_tokens", 0) for r in found)
        runs = [r["n_runs"] for r in found if "n_runs" in r]
        print(
            f"{model:<34}{scenario:<16}{len(found):>8}{wait:>10.0f}{tokens:>9.0f}"
            f"{f'{mean(runs):.1f}' if runs else '-':>7}"
        )


def main():
    tasks = {s["name"] for s in load_config()["scenarios"] if "task" in s}
    replies = [
        json.loads(p.read_text(encoding="utf-8")) | {"name": p.stem}
        for p in sorted(RESPONSES_DIR.glob("*.json"))
    ]
    replies = [r for r in replies if r["scenario"] not in tasks]
    if not replies:
        raise SystemExit("no replies found; run 'pixi run generate' first")
    with_code = [r["name"] for r in replies if r["code"]]
    images = [DATA_DIR / name for name in BLOBS]
    stems = [i.stem for i in images]
    results = HERE / "results"
    records = run_all([RESPONSES_DIR / f"{n}.py" for n in with_code], images, results / "models")

    print("\nCounts per image with channels last. With channels first: 'same' is how many of the")
    print("10 counts were unchanged, 'silent' how many changed or vanished without an error.")
    print("The layout and corrected prompts say channels are last, so do not hold those two against them.")
    print("'file' is how many successful channels-last runs put the right filename in the table.\n")
    print(f"{'reply':<48}" + "".join(f"{s[-2:]:>8}" for s in stems) + f"{'same':>7}{'silent':>8}{'file':>8}")
    print_rows(records, with_code, stems)
    baseline = results / "baseline" / "runs.jsonl"
    if baseline.exists():
        print("\nCloud baselines (one reply each, NOT ground truth)")
        old = [json.loads(line) for line in baseline.read_text().splitlines()]
        print_rows(old, list(dict.fromkeys(r["response"] for r in old)), stems)

    print("\nScripts that ran on all 10 channels-last images, before and after one retry with the")
    print("error message, and mean tokens per reply. A script that ran can still be badly wrong.\n")
    print(f"{'model':<34}{'prompt':<12}{'replies':>8}{'first':>7}{'retry':>7}{'tokens':>9}{'+retry':>9}")
    for model, scenario, n, first, after, before_tokens, all_tokens in retry_summary(replies, records):
        print(f"{model:<34}{scenario:<12}{n:>8}{first:>7}{after:>7}{before_tokens:>9}{all_tokens:>9}")
    print_costs(replies)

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
