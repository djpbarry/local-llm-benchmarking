"""Ask each model for several replies to each prompt, and save everything.

Each reply is saved to responses/<scenario>__<model id>__<repeat>.json, with
any code it contains in a .py or .sh file of the same name. Existing replies are
kept unless --force is given. With --tools, the model can run its own code before
it answers (see tool_mode.py), and "-tools" is added to the model id.
"""

import argparse
import ast
import json
import os
import re
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESPONSES_DIR = HERE / "responses"
RETRY_SUFFIX = "__retry"  # added to the name of a second try, made by retry.py
FENCE = re.compile(r"^[ \t]*```([^\n`]*)\n(.*?)^[ \t]*```[ \t]*$", re.M | re.S)


# Languages a task can ask for: the file ending, and names used on code blocks
SUFFIXES = {"python": ".py", "bash": ".sh"}
TAGS = {"python": ("python", "py", "python3", "ipython"), "bash": ("bash", "sh", "shell")}


def extract_code(text, language="python"):
    """Return (code, number of code blocks), using the longest block in the language."""
    blocks = [(lang.strip().lower(), code.strip()) for lang, code in FENCE.findall(text)]
    tagged = [code for lang, code in blocks if lang in TAGS[language]]
    candidates = tagged or [code for lang, code in blocks if not lang]
    if candidates:
        return max(candidates, key=len), len(blocks)
    if language == "python" and text.strip() and "```" not in text:
        try:
            ast.parse(text)
            return text.strip(), 0
        except SyntaxError:
            pass
    return None, len(blocks)


def post_json(url, body, api_key, timeout):
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(url, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from None


def is_local(model):
    return urllib.parse.urlsplit(model["base_url"]).hostname in ("127.0.0.1", "localhost")


def wrong_server(model):
    """Why a local server cannot be used for this model, or None if it can.

    llama.cpp answers whatever model name it is sent, so without this check
    replies could be saved under the wrong model.
    """
    if not is_local(model):
        return None
    url = model["base_url"].rstrip("/") + "/models"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            serving = [m["id"] for m in json.loads(response.read())["data"]]
    except (OSError, ValueError, KeyError) as exc:
        return f"no answer from {url} ({exc})"
    if model["model"] not in serving:
        return f"the server is running {', '.join(serving)}, not {model['model']}"
    return None


def ask(model, body, language="python"):
    """Send one request and return the reply with its settings and timing."""
    api_key = None
    if "api_key_env" in model:
        api_key = os.environ.get(model["api_key_env"])
        if not api_key:
            raise RuntimeError(f"environment variable {model['api_key_env']} is not set")

    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    clock = time.monotonic()
    result = post_json(
        model["base_url"].rstrip("/") + "/chat/completions", body, api_key, model["timeout"]
    )
    seconds = round(time.monotonic() - clock, 1)
    choice = result["choices"][0]
    text = choice["message"].get("content") or ""
    code, n_blocks = extract_code(text, language)
    return {
        "started": started,
        # Requests share the GPU, so this is not single-user speed
        "seconds": seconds, "concurrency": model["concurrency"],
        "finish_reason": choice.get("finish_reason"), "usage": result.get("usage"),
        "server": result.get("system_fingerprint"),
        "n_code_blocks": n_blocks, "code": code,
        "request": body, "message": choice["message"],
    }


def load_prompt(scenario):
    """The text to send. For a bug fix, {code} in the prompt becomes the task's broken.py."""
    if "task" not in scenario:
        return (HERE / scenario["prompt_file"]).read_text(encoding="utf-8").strip()
    folder = HERE / scenario["task"]
    prompt = (folder / "prompt.md").read_text(encoding="utf-8").strip()
    broken = folder / "broken.py"
    if broken.exists():
        # The first line says where the code came from, which the model should not see
        code = broken.read_text(encoding="utf-8").split("\n", 1)[1].strip()
        prompt = prompt.replace("{code}", code)
    return prompt


def request_reply(model, scenario, repeat):
    prompt = load_prompt(scenario)
    language = scenario.get("language", "python")
    body = {
        "model": model["model"],
        "messages": [{"role": "user", "content": prompt}],
        **model.get("params", {}),
    }
    if model.get("seeded"):
        body["seed"] = repeat
    return {
        "scenario": scenario["name"], "model_id": model["id"], "repeat": repeat,
        "quantisation": model["quantisation"], "reasoning": model["reasoning"],
        "language": language,
    } | ask(model, body, language)


def save_reply(name, record):
    # A retry of an earlier reply with this name no longer belongs to it
    for ending in (*SUFFIXES.values(), *(RETRY_SUFFIX + s for s in (*SUFFIXES.values(), ".json"))):
        (RESPONSES_DIR / f"{name}{ending}").unlink(missing_ok=True)
    if record["code"]:
        path = RESPONSES_DIR / (name + SUFFIXES[record.get("language", "python")])
        # Bash cannot read Windows line endings
        path.write_text(record["code"] + "\n", encoding="utf-8", newline="\n")
    (RESPONSES_DIR / f"{name}.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def request_all(model, jobs):
    """Run (name, function returning a record) jobs. Return how many failed."""
    print(f"{model['id']}: {len(jobs)} replies to request", flush=True)
    if jobs and (problem := wrong_server(model)):
        print(f"  SKIPPED: {problem}", flush=True)
        return len(jobs)

    def work(job):
        name, get_record = job
        try:
            record = get_record()
        except Exception as exc:  # noqa: BLE001 - report and continue
            print(f"  {name}: FAILED ({exc})", flush=True)
            return False
        save_reply(name, record)
        tokens = (record["usage"] or {}).get("completion_tokens")
        note = f", {record['n_runs']} runs" if "n_runs" in record else ""
        note += "" if record["code"] else ", NO CODE FOUND"
        print(
            f"  {name}: {tokens} tokens, {record['seconds']}s, "
            f"finish: {record['finish_reason']}{note}", flush=True,
        )
        return True

    with ThreadPoolExecutor(model["concurrency"]) as pool:
        return sum(not ok for ok in pool.map(work, jobs))


def load_config():
    return tomllib.loads((HERE / "config.toml").read_text(encoding="utf-8"))


def check_names(parser, args, config):
    """Stop if --models or --scenarios names something not in config.toml."""
    for wanted, items, key in (
        (args.models, config["models"], "id"),
        (args.scenarios, config["scenarios"], "name"),
    ):
        unknown = set(wanted or []) - {item[key] for item in items}
        if unknown:
            parser.error(f"not in config.toml: {', '.join(sorted(unknown))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", help="model ids from config.toml (default: all)")
    parser.add_argument("--scenarios", nargs="+", help="scenario names (default: all)")
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument(
        "--force", action="store_true", help="replace existing replies and delete their retries"
    )
    parser.add_argument(
        "--tools", action="store_true", help="let the model run its own code before it answers"
    )
    args = parser.parse_args()
    config = load_config()
    check_names(parser, args, config)

    get_reply, suffix = request_reply, ""
    if args.tools:
        import fetch_data
        import tool_mode

        fetch_data.main()
        tool_mode.check_sandbox(
            s for s in config["scenarios"] if not args.scenarios or s["name"] in args.scenarios
        )
        get_reply, suffix = tool_mode.request_reply, tool_mode.SUFFIX

    RESPONSES_DIR.mkdir(exist_ok=True)
    failures = 0
    for model in config["models"]:
        if args.models and model["id"] not in args.models:
            continue
        jobs = []
        for scenario in config["scenarios"]:
            if args.scenarios and scenario["name"] not in args.scenarios:
                continue
            for repeat in range(1, args.repeats + 1):
                name = f"{scenario['name']}__{model['id']}{suffix}__{repeat:02d}"
                if args.force or not (RESPONSES_DIR / f"{name}.json").exists():
                    jobs.append((
                        name,
                        lambda m=model, s=scenario, r=repeat: get_reply(m, s, r),
                    ))
        failures += request_all(model, jobs)
    if failures:
        raise SystemExit(f"{failures} requests failed or were skipped; run again to retry them")


if __name__ == "__main__":
    main()
