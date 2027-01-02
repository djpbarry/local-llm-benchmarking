"""Run every saved reply to a coding task against that task's hidden checks."""

import json
import os
from concurrent.futures import ThreadPoolExecutor

from evaluate import print_costs
from generate import RESPONSES_DIR, SUFFIXES, load_config
from runner import HERE, run_task


def outcome(record):
    """One word for a whole reply.

    solved:  passed every check
    silent:  gave wrong answers but never an error, so a user might not notice
    error:   at least one error, including code that does not load
    timeout: did not finish
    """
    if record["status"] != "ok":
        return "timeout" if record["status"] == "timeout" else "error"
    statuses = [c["status"] for c in record["checks"].values()]
    if not statuses:
        return "error"
    if all(s == "pass" for s in statuses):
        return "solved"
    return "error" if "error" in statuses else "silent"


def summarise(replies, records):
    """Rows of (model, task, replies, solved, silent, error, timeout, no code)."""
    outcomes = {r["response"]: outcome(r) for r in records}
    groups = {}
    for reply in replies:
        found = outcomes.get(reply["name"], "no code")
        groups.setdefault((reply["model_id"], reply["scenario"]), []).append(found)
    kinds = ("solved", "silent", "error", "timeout", "no code")
    return [
        (model, task, len(found), *(found.count(kind) for kind in kinds))
        for (model, task), found in sorted(groups.items())
    ]


def main():
    tasks = {s["name"]: s for s in load_config()["scenarios"] if "task" in s}
    replies = [
        json.loads(p.read_text(encoding="utf-8")) | {"name": p.stem}
        for p in sorted(RESPONSES_DIR.glob("*.json"))
    ]
    replies = [r for r in replies if r["scenario"] in tasks]
    if not replies:
        raise SystemExit("no replies to tasks found; run 'pixi run generate' first")

    results = HERE / "results" / "tasks"
    results.mkdir(parents=True, exist_ok=True)

    def work(reply):
        task = tasks[reply["scenario"]]
        solution = RESPONSES_DIR / (reply["name"] + SUFFIXES[task.get("language", "python")])
        return run_task(solution, HERE / task["task"], results / reply["name"])

    with ThreadPoolExecutor(len(os.sched_getaffinity(0))) as pool:
        records = list(pool.map(work, [r for r in replies if r["code"]]))
    (results / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))

    print("\n'solved' passed every hidden check. 'silent' gave wrong answers with no error.\n")
    print(f"{'model':<34}{'task':<16}{'replies':>8}{'solved':>8}{'silent':>8}{'error':>7}{'timeout':>9}{'no code':>9}")
    for model, task, n, solved, silent, error, timeout, none in summarise(replies, records):
        print(f"{model:<34}{task:<16}{n:>8}{solved:>8}{silent:>8}{error:>7}{timeout:>9}{none:>9}")
    print_costs(replies)

    print("\nProblems")
    for r in records:
        if outcome(r) == "solved":
            continue
        checks = r["checks"]
        passed = sum(c is not None and c["status"] == "pass" for c in checks.values())
        print(f"{r['response']}: {outcome(r)}, passed {passed} of {len(checks)}")
        if r["error"]:
            print(f"    {' '.join(r['error'].split())[:300]}")
        for name, c in checks.items():
            if c and c["status"] != "pass":
                print(f"    {name} [{c['status']}] {' '.join(c['detail'].split())[:300]}")
    for reply in replies:
        if not reply["code"]:
            print(f"NO CODE: {reply['name']} (finish: {reply['finish_reason']})")
        elif reply["finish_reason"] != "stop":
            print(f"CHECK: {reply['name']} finished with '{reply['finish_reason']}'")


if __name__ == "__main__":
    main()
