"""Let a model run its own code before it answers. Used by 'generate.py --tools'.

The model gets the usual prompt plus one line, and a run_code tool. Its code runs
in the same sandbox as everything else. It never sees a task's hidden checks:
they are not in the sandbox, and nothing here reads them.

Replies are saved under the model id plus "-tools", so that every report keeps
them apart from single replies.
"""

import json
import os
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from fetch_data import BLOBS, DATA_DIR
from generate import HERE, SUFFIXES, ask, load_prompt
from runner import run_one, run_sandboxed
from tool_check import reasoning_of

SUFFIX = "-tools"  # added to the model id
MAX_RUNS = 5  # per reply
RUN_TIMEOUT = 60  # seconds per run
MAX_OUTPUT = 6000  # characters of output sent back per run
MAX_IGNORED = 2  # times a model may ask for more runs than it has before we stop

# What the model is told. Do not change this once replies have been collected
ADDED_LINE = (
    "You can use the `run_code` tool to test your code before you answer. "
    "Reply with the complete final code in a single code block."
)
LIMITS = f"You can use this up to {MAX_RUNS} times, for up to {RUN_TIMEOUT} seconds each."
SCRIPT = (
    "Run a complete {language} script and return what it prints, including any error message. "
    "Nothing is kept between runs. " + LIMITS
)
NOTEBOOK = (
    "Run Python code as a new notebook cell in which `img` and `filename` are already defined, "
    "and return the text and tables that it shows, including any error message. Figures are "
    "counted but not returned. Nothing is kept between runs. " + LIMITS
)
NO_RUNS_LEFT = "Not run: you have no runs left. Reply with the complete final code now."
BAD_CALL = 'Not run: call `run_code` with one argument, "code", holding the code as text.'


def tool_for(scenario):
    language = scenario.get("language", "python")
    return {
        "type": "function",
        "function": {
            "name": "run_code",
            "description": SCRIPT.format(language=language.capitalize())
            if "task" in scenario else NOTEBOOK,
            "parameters": {
                "type": "object",
                "properties": {"code": {"type": "string", "description": "The code to run"}},
                "required": ["code"],
            },
        },
    }


def tidy(text):
    """Remove paths from this machine, shorten, and make sure the text can be saved."""
    for path in (sys.prefix, str(HERE)):
        text = text.replace(path, "/env")
    text = text.encode("utf-8", "replace").decode("utf-8").strip()
    if len(text) > MAX_OUTPUT:
        half = MAX_OUTPUT // 2
        text = f"{text[:half]}\n[...]\n{text[-half:]}"
    return text


def shown(display):
    """One displayed item as text. Tables may be Markdown, plain text or HTML."""
    plain = display.get("text/plain", "")
    if "text/markdown" in display:
        return display["text/markdown"]
    if "text/html" in display and (not plain or plain.startswith("<IPython")):
        return display["text/html"]
    return plain


def run_script(code, suffix):
    """Run a script on its own in the sandbox. Return (status, text for the model)."""
    with tempfile.TemporaryDirectory(prefix="llm-own-", ignore_cleanup_errors=True) as tmp:
        workdir, log = Path(tmp) / "work", Path(tmp) / "output.log"
        workdir.mkdir()
        (workdir / f"script{suffix}").write_text(
            code + "\n", encoding="utf-8", errors="replace", newline="\n"
        )
        exit_code = run_sandboxed(workdir, [], log, RUN_TIMEOUT, harness="script_harness.py")
        text = tidy(log.read_text(encoding="utf-8", errors="replace"))
    if exit_code is None:
        return "timeout", f"{text}\nStopped after {RUN_TIMEOUT} seconds.".strip()
    if exit_code:
        return "error", f"{text}\nExit code: {exit_code}".strip()
    return "ok", text or "It ran without errors, but printed nothing."


def run_cell(code):
    """Run a notebook cell on image 10 in the sandbox. Return (status, text for the model)."""
    with tempfile.TemporaryDirectory(prefix="llm-own-", ignore_cleanup_errors=True) as tmp:
        script, out = Path(tmp) / "cell.py", Path(tmp) / "out"
        script.write_text(code + "\n", encoding="utf-8", errors="replace", newline="\n")
        record = run_one(script, DATA_DIR / list(BLOBS)[0], "channels_last", out, RUN_TIMEOUT)
        if record["status"] == "timeout":
            return "timeout", f"Stopped after {RUN_TIMEOUT} seconds."
        if record["status"] == "crash":
            return "error", tidy(record["error"])
        output = json.loads((out / "output.json").read_text(encoding="utf-8"))
    parts = [output["stdout"], *map(shown, output["displays"]), output["stderr"]]
    if output["error"]:
        parts.append(output["traceback"] or output["error"])
    if output["figure_error"]:
        parts.append(output["figure_error"])
    if output["n_figures"]:
        parts.append(f"Figures shown: {output['n_figures']}")
    text = tidy("\n".join(p.strip() for p in parts if p.strip()))
    return record["status"], text or "It ran without errors, but showed nothing."


_slots = None
_slots_lock = threading.Lock()


def run_code(code, scenario):
    """Run a model's code, with no more runs at once than there are CPU cores."""
    global _slots
    with _slots_lock:
        if _slots is None:
            _slots = threading.Semaphore(len(os.sched_getaffinity(0)))
    with _slots:
        if "task" in scenario:
            return run_script(code, SUFFIXES[scenario.get("language", "python")])
        return run_cell(code)


def check_sandbox(scenarios):
    """Stop before asking for any replies if our own code does not run in the sandbox."""
    for scenario in scenarios:
        bash = scenario.get("language") == "bash"
        status, text = run_code("echo ready" if bash else "print('ready')", scenario)
        if (status, text) != ("ok", "ready"):
            raise SystemExit(f"the sandbox is not working for {scenario['name']}: {status}, {text}")


def read_call(call):
    """Return the code in a tool call, or None if the call is not usable."""
    try:
        code = json.loads(call["function"]["arguments"])["code"]
    except (ValueError, KeyError, TypeError):
        return None
    return code if call["function"]["name"] == "run_code" and isinstance(code, str) else None


def request_reply(model, scenario, repeat):
    """One whole conversation, as a record like those from generate.request_reply.

    "usage" and "seconds" cover every request and run. "steps" holds each message
    from the model, with the code it ran and what it was sent back.
    """
    language = scenario.get("language", "python")
    body = {
        "model": model["model"],
        "messages": [{"role": "user", "content": f"{load_prompt(scenario)}\n\n{ADDED_LINE}"}],
        "tools": [tool_for(scenario)],
        **model.get("params", {}),
    }
    if model.get("seeded"):
        body["seed"] = repeat
    token_limit = body["max_tokens"]  # for the whole conversation, as for a single reply

    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    clock = time.monotonic()
    messages, steps = list(body["messages"]), []
    tokens = n_runs = ignored = 0
    while True:
        reply = ask(
            model, body | {"messages": messages, "max_tokens": token_limit - tokens}, language
        )
        message, finish = reply["message"], reply["finish_reason"]
        calls = message.get("tool_calls") or []
        tokens += (reply["usage"] or {}).get("completion_tokens", 0)
        step = {
            "message": message, "finish_reason": finish, "usage": reply["usage"],
            "seconds": reply["seconds"], "runs": [],
        }
        steps.append(step)
        if not calls:
            break
        if finish == "length" or tokens >= token_limit:
            finish = "length"
            break
        if n_runs >= MAX_RUNS:
            ignored += 1
            if ignored > MAX_IGNORED:
                finish = "kept calling the tool"
                break

        sent_calls, results = [], []
        for call in calls:
            code = read_call(call)
            if n_runs >= MAX_RUNS:
                status, text, seconds = "not run", NO_RUNS_LEFT, 0
            else:
                n_runs += 1  # unusable calls count too, so that the loop must end
                run_clock = time.monotonic()
                status, text = ("not run", BAD_CALL) if code is None else run_code(code, scenario)
                seconds = round(time.monotonic() - run_clock, 1)
            step["runs"].append({"code": code, "status": status, "seconds": seconds, "sent": text})
            if code is None:  # a server may refuse a conversation with broken arguments in it
                call = call | {"function": {"name": "run_code", "arguments": "{}"}}
            sent_calls.append(call)
            results.append({"role": "tool", "tool_call_id": call["id"], "content": text})
        messages += [
            {
                "role": "assistant", "content": message.get("content") or "",
                "tool_calls": sent_calls, "reasoning_content": reasoning_of(message),
            },
            *results,
        ]

    return {
        "scenario": scenario["name"], "model_id": model["id"] + SUFFIX, "repeat": repeat,
        "quantisation": model["quantisation"], "reasoning": model["reasoning"],
        "language": language, "started": started,
        "seconds": round(time.monotonic() - clock, 1), "concurrency": model["concurrency"],
        "finish_reason": finish,
        "usage": {"completion_tokens": tokens},
        "server": reply["server"], "n_runs": n_runs,
        "n_code_blocks": reply["n_code_blocks"],
        # A message that still asks for a run is not an answer, whatever else it contains
        "code": None if calls else reply["code"],
        "request": body, "message": message, "steps": steps,
    }
