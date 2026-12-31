"""Give each script that fails one more try, by sending its error to the model.

Every saved reply is run once, on image 10 with channels last. If it stops with
an error, the model gets the original conversation plus the error, as if a
person had pasted it back. The new reply is saved as <name>__retry, and
evaluate.py then treats it like any other. Scripts that run but give a wrong
count are not retried: nothing tells the user that they are wrong.
"""

import argparse
import json
import sys

from fetch_data import BLOBS, DATA_DIR
from generate import (
    RESPONSES_DIR, RETRY_SUFFIX, ask, check_names, load_config, request_all,
)
from runner import HERE, run_all

MAX_ERROR = 6000  # characters


def error_text(record):
    """What a person would paste back, without paths from this machine."""
    text = record.get("traceback") or record["error"] or record["status"]
    for path in (sys.prefix, str(HERE)):
        text = text.replace(path, "/env")
    text = text.strip()
    if len(text) > MAX_ERROR:
        half = MAX_ERROR // 2
        text = f"{text[:half]}\n[...]\n{text[-half:]}"
    return text


def retry_reply(model, original, error):
    """Ask again with the same settings and seed as the original request."""
    prompt = (HERE / "prompts" / "retry.md").read_text(encoding="utf-8").strip()
    # Only the visible reply is sent back, not the model's reasoning
    body = original["request"] | {
        "messages": original["request"]["messages"] + [
            {"role": "assistant", "content": original["message"]["content"]},
            {"role": "user", "content": prompt.replace("{error}", error)},
        ]
    }
    kept = ("scenario", "model_id", "repeat", "quantisation", "reasoning")
    return {k: original[k] for k in kept} | {"error_sent": error} | ask(model, body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", help="model ids from config.toml (default: all)")
    parser.add_argument("--scenarios", nargs="+", help="scenario names (default: all)")
    parser.add_argument("--force", action="store_true", help="replace existing retries")
    args = parser.parse_args()
    config = load_config()
    check_names(parser, args, config)

    models = {m["id"]: m for m in config["models"] if not args.models or m["id"] in args.models}
    # Tasks are not retried yet: what the model may be told about hidden checks is undecided
    tasks = {s["name"] for s in config["scenarios"] if "task" in s}
    originals = {}
    for path in sorted(RESPONSES_DIR.glob("*.json")):
        name = path.stem
        if name.endswith(RETRY_SUFFIX):
            continue
        reply = json.loads(path.read_text(encoding="utf-8"))
        if reply["model_id"] not in models or not reply["code"] or reply["scenario"] in tasks:
            continue
        if args.scenarios and reply["scenario"] not in args.scenarios:
            continue
        if args.force or not (RESPONSES_DIR / f"{name}{RETRY_SUFFIX}.json").exists():
            originals[name] = reply
    if not originals:
        raise SystemExit("nothing to check: no replies, or all of them already have a retry")

    image = DATA_DIR / list(BLOBS)[0]
    records = run_all(
        [RESPONSES_DIR / f"{name}.py" for name in originals], [image],
        HERE / "results" / "first_run", orders=("channels_last",),
    )
    if all(r["status"] == "crash" for r in records):
        raise SystemExit(
            f"every script crashed, so the sandbox may be broken. First: {records[0]['error']}"
        )
    failed = [r for r in records if r["status"] != "ok"]
    print(f"{len(failed)} of {len(records)} scripts failed")
    for r in failed:
        print(f"  {r['response']}: {' '.join((r['error'] or '').split())[:200]}")

    failures = 0
    for model_id, model in models.items():
        jobs = [
            (
                r["response"] + RETRY_SUFFIX,
                lambda model=model, r=r: retry_reply(
                    model, originals[r["response"]], error_text(r)
                ),
            )
            for r in failed if originals[r["response"]]["model_id"] == model_id
        ]
        if jobs:
            failures += request_all(model, jobs)
    if failures:
        raise SystemExit(f"{failures} requests failed or were skipped; run again to retry them")


if __name__ == "__main__":
    main()
