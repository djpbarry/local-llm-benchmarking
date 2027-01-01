# Recommendations after an outside review

Written 1 January 2027, from a review of this repo at commit `4096724`. These are suggestions, not decisions. Agree the order, and any open question below, with the user before building.

## What was checked

The saved replies were re-run in the repo's own `bwrap` sandbox, on a different Linux machine with no GPU.

- **Coding tasks:** all 60 results match the README.
- **Cell counting:** the first-try and after-retry totals match for all five model settings. Only images 10 and 16 were run, channels last. "Plausible" was taken as 18-27 on image 10 and 18-45 on image 16.
- **Waits and token counts:** the medians match, recalculated from the saved JSON files.
- **Not checked:** the speed test, channels-first results, overlays, and anything that needs a model server.

## How to read the current results

| Claim | Strength | Why |
|---|---|---|
| With the 11GB file at low or medium effort, the precise prompt prevents silent errors | Strong | 13 of 20 silently wrong without the layout, 0 of 10 with it (Fisher's exact test, p = 0.001) |
| Low effort has more silent errors with the 11GB file than at full precision | Borderline | 8 of 15 against 2 of 15 (p = 0.05), and the server software differed too |
| Medium effort is worse than low at coding | Weak | Rests on `csv_header` alone: 1 of 5 against 5 of 5 (p = 0.048), picked out after looking at four tasks. Over all four tasks, p = 0.11 |
| The 11GB file is worse than full precision at `xhigh` | Not shown | 12 of 15 against 14 of 15 (p = 0.60) |

These tests treat every reply as independent. Replies share prompts and seeds, so the real evidence is a little weaker than the p-values suggest.

### Suggested README change: waits on a home card

The coding and cell counting waits for the 11GB file at low and medium effort were measured at about 33 tokens per second per request, with four at once. ByteShape publishes the same speed (33.05) for the same file on an RTX 5060 Ti 16GB: https://byteshape.com/blogs/Qwen3.8-27B/

So those waits are roughly what a 16GB card would give **for one request at a time**. The README only says that a home card will differ. It could say this instead, with these limits:

- It is an estimate from a published figure, not a measurement.
- It ignores the time to read long prompts, which will matter more for work on existing code.
- Context is tight on 16GB, especially at `xhigh`.

The cluster's main advantage is then parallel work, not the speed of a single reply.

## Recommended work, in order

### 1. Let the model run its own code

**Why:** three of the four medium-effort failures on `csv_header` crash on the example file printed in the prompt. One test run would have exposed them. Coding agents work this way, so it is also closer to real use. It may make the quick settings good enough, which would change the main conclusion.

**What to build:** a separate mode in which the model can run code in the existing sandbox, see the output, and revise before giving a final answer.

- **Never reveal the hidden checks**, their results, or how many passed. The model may only see the output of code it chose to run.
- **Give it only what a user would have:** the prompt, its examples and, for cell counting, one image. Use image 10, as `retry.py` does now.
- **Set limits** on the number of runs, the time for each run, and the total tokens. Five runs is a reasonable start.
- **Keep the existing sandbox rules:** no network, no API keys, no unsandboxed fallback.
- **Save every step**, including the code, output, tokens and time.
- **Report it separately** from the single-reply results. Use the same prompts, seeds and number of repeats, so the two can be compared.

Start with the 11GB Qwen at low and medium effort. Include the `specific` and `clarified` prompts, because the important question is whether running code also reduces **silent** errors. It may not: a script that counts 3 cells gives no error.

**Report:** solved, silent, error, no code, total wait and total tokens, with and without the ability to run code.

**Open questions for the user:**

- Use tool calls, or a simpler loop that runs the code in each reply and sends back the output? Tool calls are closer to a real agent, but have not been tested on either server.
- Combine this with the proposed function lookup tool, or test that separately? Separately is clearer, as running code may already fix most wrong function calls.

### 2. Give a cloud model the same coding tasks

**Why:** the README cannot yet say how much is lost by using an open model, because no cloud model has been given the coding tasks.

- Use the same prompts, five replies per task, and the same checks.
- DeepSeek Flash is a good first choice: it is cheap, and its API is OpenAI-compatible, so `generate.py` should need little or no change. Check the current model name and supported settings first.
- Add a stronger model if the budget allows. Claude needs Anthropic support in `generate.py`.
- Record the reasoning setting, tokens and wait.
- Collect cell counting replies too, so the cloud baselines have five replies instead of one.

**Needs from the user:** approval for the cost, and an API key in `.env`, not in the chat.

### 3. Separate the two changes in the precise prompt

**Why:** `corrected.md` gives the array layout and also describes the nuclei, so the improvement cannot be pinned on either.

- Add a prompt that is `clarified.md` plus **only** the array shape and channel order.
- Run it with the 11GB Qwen at low and medium effort, with five replies each.
- If silent errors disappear, the layout is what matters. That would give a simple rule for colleagues: always state the array's shape and axis order.
- Compare crashes as well. At full precision and low effort, the notes say that mentioning touching nuclei led two scripts to try a watershed, and both went wrong.

### 4. Run the harder tasks, then a faster model

**Why:** low effort solved all 20 replies to the current tasks, so they cannot show where the model's limits are.

1. Run `delaunay`, `scaling_fit` and `grow_cells` with the 11GB Qwen at low effort, as already planned.
2. Run the full-precision Qwen at low effort on all seven coding tasks, also as planned. This helps to show whether compression matters.
3. Run Qwen4 35B-A3B at low effort on everything. It should be much faster, because it uses only about 3B parameters per token.
4. Add a few tasks that need changes across more than one file, or in a longer existing script. All the current tasks are short and self-contained, unlike much day-to-day work.

### 5. Count image 16 by hand

**Why:** plausible scripts range from 22 to 40 on image 16, so it separates them better than image 10 does. Until it is counted, nothing here measures accuracy.

- The user should count **before** looking at the contact sheet for that image.
- Write down the rules first: touching nuclei, nuclei cut off by the image edge, and small bright specks.
- If possible, ask a second person to count it too. The difference between two people shows how much error is acceptable.
- Then count the other nine images and add accuracy scoring.

This needs no GPU or code, so it can be done at any time.

## Before sharing the repo widely

`CLAUDE.md` is public and contains a username, cluster paths, the GPU driver version and details of the sandbox setup. The user may want to check that their IT team is happy with this. If not, move those details to a file that git ignores. Removing them from the current version would leave them in the git history.

## Questions this work should answer

1. Are low or medium effort safe enough for well-specified tasks once the model can run its own code?
2. How much quality is lost compared with a cheap cloud model?
3. What must a prompt state to avoid silent errors?
4. Is a 16GB card enough, or does the work need 24GB or the cluster?
