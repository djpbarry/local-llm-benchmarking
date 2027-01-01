"""Measure how a local model server slows down as more requests arrive at once.

Every request generates the same number of tokens, whatever the model wants to
say, so the results depend on the server and not on the length of the replies.
The replies themselves are thrown away.
"""

import argparse
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from statistics import median

from generate import HERE, check_names, is_local, load_config, post_json, wrong_server


def server_slots(model):
    """How many requests llama.cpp works on at once, or None for other servers."""
    url = model["base_url"].rstrip("/").removesuffix("/v1") + "/props"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.loads(response.read()).get("total_slots")
    except (OSError, ValueError):
        return None


def timed_request(model, prompt, number, tokens):
    """Send one request and return (tokens generated, seconds)."""
    body = {
        "model": model["model"],
        # A different start to each prompt, so the server cannot reuse earlier work
        "messages": [{"role": "user", "content": f"Request {number}.\n\n{prompt}"}],
        **model.get("params", {}),
        "max_tokens": tokens, "ignore_eos": True, "seed": number,
    }
    start = time.monotonic()
    result = post_json(
        model["base_url"].rstrip("/") + "/chat/completions", body, None, model["timeout"]
    )
    return result["usage"]["completion_tokens"], time.monotonic() - start


def measure(model, prompt, at_once, tokens, first_number):
    """Send some requests at the same moment and summarise how long they took."""
    start = time.monotonic()
    with ThreadPoolExecutor(at_once) as pool:
        replies = list(pool.map(
            lambda i: timed_request(model, prompt, first_number + i, tokens), range(at_once)
        ))
    wall = time.monotonic() - start
    return {
        "at_once": at_once,
        "tokens": [n for n, _ in replies],
        "seconds": [round(s, 2) for _, s in replies],
        "each": round(median(n / s for n, s in replies), 1),  # tokens per second
        "total": round(sum(n for n, _ in replies) / wall, 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="a model id from config.toml")
    parser.add_argument("--at-once", nargs="+", type=int, default=[1, 2, 4, 8, 16])
    parser.add_argument("--tokens", type=int, default=1000, help="generated per request")
    parser.add_argument(
        "--reply", type=int, default=15000, help="reply length for the estimated wait, in tokens"
    )
    args = parser.parse_args()
    args.models, args.scenarios = [args.model], None
    config = load_config()
    check_names(parser, args, config)
    model = next(m for m in config["models"] if m["id"] == args.model)
    if not is_local(model):
        parser.error("this only tests local servers: cloud requests cost money")
    if problem := wrong_server(model):
        raise SystemExit(problem)

    slots = server_slots(model)
    prompt = (HERE / "prompts" / "specific.md").read_text(encoding="utf-8").strip()
    print(f"{model['model']}, {model['quantisation']}, {args.tokens} tokens per request")
    if slots:
        print(f"The server works on up to {slots} requests at once")
    timed_request(model, prompt, 0, 16)  # the first request after start-up can be slow

    wait = f"min per {args.reply:,}"
    print(f"\n{'at once':>8}{'tok/s each':>12}{'tok/s total':>13}{wait:>17}")
    levels, number = [], 1
    for at_once in args.at_once:
        level = measure(model, prompt, at_once, args.tokens, number)
        number += at_once
        levels.append(level)
        notes = []
        if slots and at_once > slots:
            notes.append("some requests had to queue")
        if min(level["tokens"]) < args.tokens:
            notes.append("some replies were short, so do not trust this row")
        print(
            f"{at_once:>8}{level['each']:>12}{level['total']:>13}"
            f"{args.reply / level['each'] / 60:>17.1f}  {'; '.join(notes)}", flush=True,
        )

    now = datetime.now(timezone.utc)
    folder = HERE / "results" / "speed"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{model['id']}__{now:%Y%m%d-%H%M%S}.json"
    path.write_text(json.dumps({
        "model_id": model["id"], "model": model["model"], "quantisation": model["quantisation"],
        "started": now.isoformat(timespec="seconds"), "slots": slots,
        "tokens_per_request": args.tokens, "levels": levels,
    }, indent=2), encoding="utf-8")
    print("\n'each' is the median speed of one request, including reading the prompt.")
    print("Long replies slow down as they grow, so the estimated wait is a best case.")
    print(f"Saved to {path}")


if __name__ == "__main__":
    main()
