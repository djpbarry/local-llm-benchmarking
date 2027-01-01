"""Check that a local model server handles tool calls, before we rely on them.

The model is offered a tool that runs code and asked to use it. Nothing it
writes is run: it gets a made-up result, which its answer should then repeat.
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor

from generate import ask, check_names, is_local, load_config, wrong_server

TOOL = {
    "type": "function",
    "function": {
        "name": "run_code",
        "description": (
            "Run a complete Python script and return what it prints, including any error message. "
            "Nothing is kept between runs."
        ),
        "parameters": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "The script to run"}},
            "required": ["code"],
        },
    },
}
# Quotes, tags, backslashes and indents are the parts most likely to be damaged on the way
CODE = r'''
import re
text = "one 'two' <three> & \"four\"\n"
for word in re.findall(r"<(\w+)>", text):
    if word:
        print(word, open("number.txt").read())
'''.strip()
PROMPT = f"""Run exactly this script with the `run_code` tool, then tell me the number that it prints:

```python
{CODE}
```"""
ANSWER = "48213"


def reasoning_of(message):
    """vLLM and llama.cpp use different names for the model's reasoning."""
    return message.get("reasoning_content") or message.get("reasoning") or ""


def try_once(model, seed):
    """One request, one made-up result and one answer. Return what worked."""
    body = {
        "model": model["model"], "messages": [{"role": "user", "content": PROMPT}],
        "tools": [TOOL], **model.get("params", {}), "seed": seed,
    }
    first = ask(model, body)
    message = first["message"]
    found = {"called": False, "code": False, "answered": False, "reasoning": None, "note": ""}
    calls = message.get("tool_calls") or []
    if len(calls) != 1 or calls[0]["function"]["name"] != "run_code":
        found["note"] = f"{len(calls)} calls, finish: {first['finish_reason']}, text: {message.get('content')!r}"
        return found
    try:
        code = json.loads(calls[0]["function"]["arguments"])["code"]
    except (ValueError, KeyError, TypeError):
        found["note"] = f"bad arguments: {calls[0]['function']['arguments']!r}"
        return found
    found["called"] = True
    found["code"] = code.strip() == CODE
    if not found["code"]:
        found["note"] = f"the code changed: {code!r}"

    def reply_to_result(reasoning):
        earlier = {
            "role": "assistant", "content": message.get("content") or "", "tool_calls": calls,
            "reasoning_content": reasoning,
        }
        result = {"role": "tool", "tool_call_id": calls[0]["id"], "content": f"three {ANSWER}"}
        return ask(model, body | {"messages": [*body["messages"], earlier, result]})

    second = reply_to_result(reasoning_of(message))
    text = second["message"].get("content") or ""
    found["answered"] = ANSWER in text and "<tool_call>" not in text
    if not found["answered"]:
        found["note"] += f" answer: {text!r}, finish: {second['finish_reason']}"
    if reasoning_of(message):
        # A longer prompt with the reasoning than without it means that the model can see it
        without = reply_to_result("")
        found["reasoning"] = (
            second["usage"]["prompt_tokens"] > without["usage"]["prompt_tokens"]
        )
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="a model id from config.toml")
    parser.add_argument("--tries", type=int, default=8)
    args = parser.parse_args()
    args.models, args.scenarios = [args.model], None
    config = load_config()
    check_names(parser, args, config)
    model = next(m for m in config["models"] if m["id"] == args.model)
    if not is_local(model):
        parser.error("this only tests local servers: cloud requests cost money")
    if problem := wrong_server(model):
        raise SystemExit(problem)

    def work(seed):
        try:
            return try_once(model, seed)
        except Exception as exc:  # noqa: BLE001 - report and continue
            return {"called": False, "code": False, "answered": False, "reasoning": None,
                    "note": f"FAILED ({exc})"}

    with ThreadPoolExecutor(model["concurrency"]) as pool:
        tries = list(pool.map(work, range(1, args.tries + 1)))
    with_reasoning = [t for t in tries if t["reasoning"] is not None]
    print(f"{model['id']}, {len(tries)} tries")
    print(f"  called the tool:              {sum(t['called'] for t in tries)}")
    print(f"  code arrived unchanged:       {sum(t['code'] for t in tries)}")
    print(f"  used the result to answer:    {sum(t['answered'] for t in tries)}")
    print(
        f"  earlier reasoning sent back:  {sum(t['reasoning'] for t in with_reasoning)} "
        f"of {len(with_reasoning)} that had any"
    )
    for seed, t in enumerate(tries, start=1):
        if t["note"]:
            print(f"  try {seed}: {t['note'].strip()[:600]}")


if __name__ == "__main__":
    main()
