# Local LLM evaluation for coding and image analysis

## Goal

Find out whether open-weight models are good enough, and quick enough, for small, well-specified coding and data analysis tasks, on the user's work cluster or on a home PC. Claude or DeepSeek would still do the planning and broader work.

The aim is to **depend less on individual providers**, not to save money. The results will also inform the choice of GPU for a new home PC. The user does not want to spend thousands on a card, so 16GB or 24GB is the realistic range.

**Change of emphasis, 31 December 2026.** After seeing how long `xhigh` replies take, the user said that waiting 6-15 minutes per reply on a home card is not feasible for day-to-day work. They see running open models on the cluster as a reasonable compromise, mainly because **it can work on several tasks in parallel**. They also want the results to be useful to share with colleagues. So:

- Report waiting time beside quality for every model and setting.
- Look for settings that are both quick and safe, not just the most reliable one.
- Measure how many requests the A100 can handle at once before each one slows down.

Two parts to build:

1. **Serving:** run open models with vLLM on one A100 on the user's work cluster.
2. **Evaluation:** send the same tasks to local and cloud models, run the code they return, and score it.

## Current state

Last updated 2 January 2027.

All replies and retries so far are in git. The next 105 replies, for letting the model run its own code, have not been collected yet.

**In progress:**

- **Compressed Qwen files and two other models:** the 11GB Qwen file has been tested at low, `medium` and `xhigh` effort, except that the three harder coding tasks have only been run at low effort, and the layout prompt has not been run at `xhigh`. The other files have not been run. See "Qwen3.8 27B, 3.2-bit".
- **Ten new tasks from the user's repos:** the task framework and seven tasks are built. Tasks 3, 5 and 8, which are harder, were added on 1 January 2027. All seven pass their tests on the cluster, and both the full-precision and 11GB Qwen have been given them at low effort. The user approved the prompts the same day, so they are now fixed.
- **Speed test:** done for the 11GB Qwen with llama.cpp and the full-precision Qwen with vLLM. See "Speed test".

**Working on the cluster:**

- vLLM serves Qwen3.8 27B at full precision on the A100.
- All 44 evaluation tests passed on 2 January 2027, and `baseline` matches all 80 channels-last counts. Twelve more have been added since. Seven pass on the Windows PC, and the other five need the sandbox.
- Tool calls work with llama.cpp and the 11GB Qwen. They have not been tested with vLLM.
- `generate`, `retry` and `evaluate` work. The 38 full-precision Qwen replies in git (15 at low effort, 15 at `xhigh` and 8 retries) have been evaluated.
- `sheet` works. The user has opened the contact sheet and looked at image 10.

**Main finding so far:** `xhigh` effort plus one retry gives 14 of 15 working scripts with plausible counts, for about 8 times the tokens of low effort. Low effort stays at 10 of 15 plausible, plus 2 that silently use the wrong channel. This is one model on one task, and accuracy has not been measured. The 11GB compressed file gave 12 of 15 with the same settings, and solved all 20 replies to the four new coding tasks. 

**Second finding, 1 January 2027: the quick settings look usable only if the prompt is precise.** With the 11GB file, low and `medium` effort are about 3-10 times quicker than `xhigh`. When the prompt gave the array layout, both had 5 of 5 plausible after a retry. When it did not, 13 of 20 scripts silently used the wrong part of the image, against 0 of 10 at `xhigh`. Low effort also solved 32 of 35 replies to coding tasks, with 2 silent errors. This fits the intended workflow, where a stronger model writes the specification. **On 2 January, one added line giving the array's shape and axis order was enough to stop the silent wrong counts** (0 of 10). See "Local model results".

**Third finding, 1 January 2027: for several requests at once, full precision on vLLM beats the 11GB file on llama.cpp.** With 16 at once it gets through 1.6 times as much work, and each reply takes only 15% longer than a request on its own. See "Speed test".

The three `pixi.lock` files used on the cluster are in git, so later runs use the same package versions. The root and `eval/` ones were made on the cluster, and the `llama/` one on the Windows PC. Pixi on the cluster has since renamed a platform label in the `llama/` one, with the same packages.

**Next steps:**

An outside review, `RECOMMENDATIONS.md`, was considered on 1 January 2027, and the order below takes it into account. The user gave the go-ahead for steps 1 and 4 the same day. Step 6 still needs one.

1. **Layout-only prompt:** done on 2 January 2027. The layout line is enough to prevent silent wrong counts. See "the layout-only prompt" under "Local model results".
2. **Full-precision Qwen, low effort:** done, and added to `README.md`. See "Qwen3.8 27B, full precision, low effort: coding tasks".
3. **11GB Qwen:** done. All seven coding tasks and all four cell counting prompts have been run at low effort.
4. **Let the model run its own code:** built on 2 January 2027, but not yet run on the cluster. Run the tests, then collect the replies. This is the next step. See "Letting the model run its own code".
5. **Qwen4 35B-A3B** (`serve-qwen4`) at low effort on everything. It should be much faster. Muse Glimmer comes after it. Then add tasks that change several files or a longer script, and build tasks 4, 6 and 10 if they are still needed.
6. **Cloud comparison:** the coding tasks and cell counting, five replies each, starting with DeepSeek Flash. Check its current name, settings and price first. Nothing loads `.env` yet, so that needs adding. The user has to agree the cost and run it with their own key.

At any time, without a GPU:

- **Manual counts**, then accuracy scoring. Start with image 16, and count without looking at the contact sheet, which shows the models' counts. The user has seen the sheet, at least for image 10. Write down the rules first (touching nuclei, the image edge, small specks), and ask a second person to count too if possible.
- **Overlays:** have the user judge the others in the contact sheet, especially image 16.

**Waiting for the user to decide:**

- Build the function lookup tool at the same time? Claude and the review both suggest testing it separately.
- Pay for a cloud comparison?
- Move the cluster details out of this public file? They would stay in the git history.

Speculative decoding has not been tried. See "Not built yet" for the rest.

**How strong the findings are** (Fisher's exact test, from the review, recalculated by Claude). Replies share prompts and seeds, so the evidence is a little weaker than these suggest:

| Claim, for the 11GB file | p |
|---|---|
| Low and `medium` effort: fewer silent errors with the precise prompt (0 of 10 against 13 of 20) | 0.001 |
| Low and `medium` effort: fewer silent errors with the layout line than with `clarified` (0 of 10 against 7 of 10) | 0.003 |
| Low effort: more silent errors than full precision (8 of 15 against 2 of 15) | 0.05, and the servers differ |
| `medium` worse than low at coding (16 of 20 against 20 of 20) | 0.11, or 0.048 for `csv_header` alone |
| `xhigh`: worse than full precision (12 of 15 against 14 of 15) | 0.60, so not shown |

`README.md` (added 1 January 2027) explains the project to colleagues and summarises the key findings in tables. Update it whenever results here change. Its two plots are drawn by `plots/make_plots.py` from numbers typed at the top of that file, because the raw results are not in git. To redraw them on the Windows PC, run `pixi run --no-install --manifest-path testing/pixi.toml python plots/make_plots.py` from the project directory. The repo is public, including this file, and its licence is GPL v3.

The user runs all cluster commands and pastes back the output. They sync code with git: commit and push from the Windows PC, then pull on the cluster.

## The user's setup

Everything runs on the cluster, not on the user's Windows PC. Confirmed from interactive sessions on a GPU node, 29 December 2026:

| Item | Value |
|---|---|
| GPU | 1x NVIDIA A100-SXM4-80GB |
| Driver | 580.196.07, CUDA 13.0 |
| Compiler | GCC 14.2.0, from a cluster module |
| glibc | **2.28**, too old for some ready-made Python packages |
| Internet | The GPU node can reach huggingface.co |
| Scheduler | Slurm |
| Project directory | `/nemo/stp/lm/working/barryd/hpc/projects/stps/lm/barryd/local-llm-benchmarking` |
| Storage | 1.4TB free on `/nemo/stp`, but shared and 98% full |
| Home directory | 5GB quota, about 700MB free. **Never put environments or models here**. `~/.cache` is a symlink to project storage, so caches there are fine |
| `$SCRATCH` | Not set |
| Sandboxing | `/usr/bin/bwrap` is installed, and unprivileged user namespaces work |
| Apptainer | Available as module `Apptainer/1.4.2`. Not needed so far |
| uv | Not on the PATH |
| Session | Many cluster Python modules and conda `base` were loaded |

The user manages Python environments with **pixi**. Give pixi instructions, not conda, venv or uv.

### Ask the user for

- Manual cell counts for the 10 test images. The user has agreed to do these. Ask how they treated nuclei that touch each other or the image edge. Accuracy cannot be scored without them.
- A check of the wording in `eval/prompts/corrected.md`.
- API keys for the cloud baselines, if these are to be re-run. The user should put them in a `.env` file (ignored by git), not in the chat.

## Serving

```bash
cd /nemo/stp/lm/working/barryd/hpc/projects/stps/lm/barryd/local-llm-benchmarking

pixi install
pixi run check         # should name the A100
pixi run kernels       # one-off; repeat after every vLLM upgrade
pixi run serve-test    # Qwen/Qwen3-0.6B, proves that serving works
pixi run serve         # Qwen/Qwen3.8-27B
```

`PIXI_CACHE_DIR` does not need setting. Pixi's warning about its cache being on a network filesystem is harmless.

Test from the same node with `curl http://127.0.0.1:8000/v1/models`. The API is OpenAI-compatible, at `http://127.0.0.1:8000/v1/chat/completions`.

### Serving compressed models

vLLM cannot run the GGUF files a home PC would use, so `llama/` has its own pixi environment with llama.cpp (build 13842, CUDA 12.9 version). On the cluster, 31 December 2026, it installed, `check` listed the A100, and `serve-qwen-11gb` loaded with 4 slots of 65,536 tokens. The other three have not been run. Its "unused tensor blk.64" warnings are harmless: that layer is only for speculative decoding. Stop vLLM first, then from `llama/`:

```bash
pixi install
pixi run check             # should list the A100
pixi run serve-qwen-11gb   # or serve-qwen-13gb, serve-muse, serve-qwen4
```

Then, in another terminal on the same node, from `eval/`, use the matching ID:

| Serve task | `--models` ID | Download |
|---|---|---|
| `serve-qwen-11gb`, or `serve-qwen-11gb-16` for 16 requests at once | `qwen3.8-27b-3.2bit-xhigh`, `-medium` or `-low` | 11GB |
| `serve-qwen-13gb` | `qwen3.8-27b-3.8bit-xhigh` | 13GB |
| `serve-muse` | `muse-glimmer-1.5-q4-xhigh` or `-low` | 16GB |
| `serve-qwen4` | `qwen4-35b-a3b-iq4-xhigh` or `-low` | 32GB |

- **Wrong model:** llama.cpp answers whatever model name it is sent. `generate` and `retry` therefore check `/v1/models` on local servers, and skip a model that is not running. Keep `--alias` the same as `model` in `config.toml`.
- **Sampling:** llama.cpp uses `min_p` 0.05 by default and vLLM uses none, so `config.toml` sets it to 0.
- **Chat template:** the one in the byteshape files gives the same prompt as the original for our requests, and also defaults to `xhigh`.
- **Different server:** a small difference from the vLLM results could come from llama.cpp, not compression. If the results are clearly worse, run a 16-bit or 8-bit GGUF as a control.
- **Sample size:** with 15 replies, only a large drop will be visible.

### What has been tested

On the cluster, 29 December 2026, with vLLM 0.36.0, PyTorch 2.14.0 (CUDA 13.0) and `llguidance` 1.6.1:

- `check`, `kernels`, `serve-test` and `serve` all work.
- **Qwen3.8 27B at bfloat16:** the weights take 50.1GiB, leaving about 21.7GiB for context. That is 318,743 tokens, or 4.86 simultaneous requests at 65,536 tokens each.
- **Start-up:** about 9 minutes for the first run, including a 96-second download and 173 seconds loading weights.
- **Speed:** 478 tokens in 17 seconds for one request at low reasoning effort, so about 28 tokens per second. This is one measurement.
- **First reply:** the code looked right, but comments in its usage example gave wrong component counts (4 and 2; both should be 3 by hand count). This is an example of a confident silent error.

Not tested on vLLM: structured output, tool calls, long contexts, any other large model, or any 4-bit model.

### Known pitfalls

- **glibc 2.28:** `llguidance` 1.7.x, which vLLM 0.36 asks for, has no ready-made build for the cluster's glibc, so pixi would try to compile it with Rust. `pixi.toml` therefore pins it to 1.6.1, which is outside vLLM's declared range. It is used for structured output, such as forcing replies to match a JSON schema. If that misbehaves, suspect this pin first.
- **Keep `glibc = "2.28"` in the root, `eval/` and `llama/` `pixi.toml` files.** Raising it would let pixi install packages that fail on the cluster. If a future upgrade starts compiling a package, look for an older version with a `manylinux_2_28` (or lower) wheel.
- **`pip` must stay under `[pypi-dependencies]`.** The `kernels` task needs it. The conda version brings in setuptools 84, but vLLM 0.36.0 needs a version below 81.
- **Module leakage:** cluster modules can put other Python packages on the path. `pixi.toml` clears `PYTHONPATH`, but still run `module purge` first.
- **CUDA and glibc settings** are in the `platforms` entry of `pixi.toml`, replacing the deprecated `[system-requirements]` table.
- **Pixi on the Windows PC** fails with a certificate error. To check that an environment resolves, unset `SSL_CERT_FILE` and use `pixi lock --tls-root-certs system` on a copy in a temporary folder. Do not turn certificate checks off.
- **Wrong package:** `pixi` on PyPI is an unrelated project. Do not `pip install pixi`.
- **Access:** keep `--host 127.0.0.1`. Other users on the same node can still reach the server, so add `--api-key` if that matters. Port 8000 may be in use on a shared node.
- **Thinking:** Qwen3.8 defaults to its highest reasoning effort (`xhigh`), which can be slow. `reasoning_effort` (`low`, `medium`) and `enable_thinking: false` can be passed through `chat_template_kwargs`. Record the setting with every result.
- **Sampling:** vLLM uses each model's own defaults unless told otherwise. For Qwen3.8 27B these are temperature 1.0, top-k 20 and top-p 0.95. `eval/config.toml` sets them explicitly.

## Models to test

Checked on Hugging Face, 31 December 2026. The Qwen and Muse Glimmer models are Apache 2.0. The other licences have not been checked.

| Model | Why | Status |
|---|---|---|
| Qwen3.8 27B | Best results so far. Often ranked first for 24GB | Tested at full precision. Compressed files configured |
| Muse Glimmer 1.5 30B (Meta, December 2026) | Different provider, built for coding. Its 15.7GB file is close to Meta's own 4-bit version. For 24GB | Configured |
| Qwen4 35B-A3B (December 2026) | Mixture of experts, so much faster. 20.5GB, plus an 11.5GB table that can stay on disk or in RAM. For 24GB; 16GB needs 2-bit files | Configured |
| Gemma 4 31B (Google) | Different provider. Google's own 4-bit file is 17.7GB. For 24GB | Second round |
| Devstral Small 2 24B (Mistral) | Different provider, and fits 16GB (10-12GB files). A year old | Second round |

The reasoning and tool-call parsers in the root `pixi.toml` are specific to Qwen.

Test each model in two forms:

1. **Full precision**, or the highest that fits in 80GB, to see the model at its best.
2. **Compressed**, at a size that would run at home. Use the same GGUF files as a home PC would, with llama.cpp.

Estimated size of the weights, from parameter counts. Context needs extra memory. Only the first full-precision figure has been confirmed:

| Model | Full precision | 4-bit |
|---|---|---|
| Qwen 27B | ~54GB, fits | ~14-18GB: too big or very tight for 16GB, fits 24GB. Files of 11-13GB also exist, see below |
| Gemma 31B | ~62GB, should fit | ~16-19GB: needs 24GB |
| Qwen 35B-A3B | ~70GB (65GiB): tight on 80GB, but worth trying before 8-bit | ~18-21GB: 24GB, or 16GB plus system RAM |

Quality should broadly carry over to a home PC if the same quantised files are used. Speed on an A100 will not.

### Can Qwen3.8 27B run on a home card?

Looked up 30 December 2026. **Published figures, not our own tests.** Probably yes on 24GB, and possibly on 16GB, because good files now exist below 4-bit.

| GGUF file (`byteshape/Qwen3.8-27B-GGUF`) | Size | Score relative to bfloat16 | RTX 5060 Ti 16GB | RTX 4080 16GB | RTX 3090 24GB | RTX 4090 24GB |
|---|---|---|---|---|---|---|
| IQ3_S, 3.23 bits | 11.0GB | 98.7% | 33 tok/s | 52 | 49 | 68 |
| IQ4_XS, 3.84 bits | 13.1GB | 99.6% | 29 tok/s | 46 | 46 | 59 |

- **Source:** https://byteshape.com/blogs/Qwen3.8-27B/. ByteShape makes these files, so its quality scores are not independent. They cover general benchmarks, not image analysis. Speeds are for one request without speculative decoding, which it says adds 1.4-1.8 times.
- **Independent speed test:** a larger 16.7GiB file on an RTX 3090 ran at 40 tok/s at 4k context and 34 at 64k, using about 22GB (https://www.hardware-corner.net/qwen3-8-27b-hardware-tests/).
- **Context memory (our estimate from the model's config):** 64KiB per token at 16-bit, so 2GiB for 32k and 4GiB for 64k. Allow about 1GiB more for overheads, plus whatever the desktop uses. The longest `xhigh` reply was 40,813 tokens (11GB file, `sacct` task), so allow about 48k at that effort.
- **Fit:** on 16GB, the 3.23-bit file should fit with 40-48k context, which is only just enough for `xhigh`, and the 3.84-bit file would be very tight. Both fit easily on 24GB.
- **UK prices, 30 December 2026** (specprice.co.uk): RTX 5060 Ti 16GB £717 new, RTX 5070 Ti 16GB £1,289 new, RTX 3090 24GB about £1,250 used. No new 24GB consumer card was in stock at the shops it tracks.
- **Test agreed, 11GB file done at `xhigh`, 13GB file not run:** both files on the A100 with llama.cpp, using the same prompts, repeats, `xhigh` effort and retry. Compare with 10 of 15 first time and 14 of 15 after a retry. This tests quality, not home speed.

## Evaluation code

In `eval/`, with its own pixi environment. Run these from `eval/`:

| Command | What it does |
|---|---|
| `pixi run test` | Runs the 56 tests |
| `pixi run python tool_check.py --model <id>` | Checks that a local server handles tool calls. Nothing the model writes is run |
| `pixi run speed --model <id>` | Measures speed with 1, 2, 4, 8 and 16 requests at once. Options: `--at-once`, `--tokens`, `--reply`. See "Speed test" |
| `pixi run baseline` | Runs the 8 saved cloud responses and compares the counts with "Baseline results" |
| `pixi run generate` | Requests replies from the models in `config.toml`. Options: `--models`, `--scenarios`, `--repeats` (default 5), `--force`, and `--tools` to let the model run its own code first |
| `pixi run retry` | Runs each reply on image 10, and sends any error back to the model for one more try. Needs the model server. Options: `--models`, `--scenarios`, `--force` |
| `pixi run evaluate` | Runs every saved cell counting reply on all 10 images in both channel orders. Shows the counts beside the baselines, whether each table names the right file, the error messages, how many scripts ran before and after a retry, and the median wait and tokens |
| `pixi run tasks` | Runs every saved reply to a coding task against its hidden checks. Shows how many were solved, silently wrong or failed with an error, and the median wait and tokens |
| `pixi run sheet` | Puts the overlays in `results/contact_sheet.html`, for a person to judge. Shows images 10 and 16 unless given `--images 10 13` or `--images all` |

| File | Purpose |
|---|---|
| `config.toml` | Models and scenarios. `params` is added to each request |
| `prompts/` | `specific.md` is the unchanged original. `clarified.md` differs only in clearly asking for a count. `layout.md` adds one line to that, with the array shape and channel order. `corrected.md` also gives the array shape, channel order and what the nuclei look like |
| `generate.py` | Saves the full reply, settings, token counts and timing as `responses/<scenario>__<model id>__<repeat>.json`, with the code in a matching `.py` |
| `retry.py`, `prompts/retry.md` | Saves second tries as `responses/<name>__retry.json` and `.py`, with the error that was sent |
| `runner.py` | Runs each script in a sandbox with a timeout |
| `harness.py` | Runs inside the sandbox. Behaves like a notebook cell and captures output, tables and figures |
| `tasks/<name>/` | One coding task: `prompt.md`, hidden checks in `check.py`, a `reference` solution and, for a bug fix, `broken.py` |
| `tool_mode.py`, `script_harness.py` | Let a model run its own code in the sandbox before it answers (`generate --tools`) |
| `task_harness.py`, `evaluate_tasks.py` | Run a task's checks inside the sandbox, and report the results |
| `speed_test.py` | Measures how a local server slows down as more requests arrive at once |
| `counts.py` | Finds the cell count in Markdown tables, HTML tables or, failing that, loose text |
| `contact_sheet.py` | Builds the overlay page from the results of `evaluate` and `baseline` |
| `fetch_data.py` | Downloads the 10 images, pinned to one commit and checked by hash |

Images go in `eval/data/` and outputs in `eval/results/`. Git ignores both.

**Tested on the cluster, 30 December 2026:**

- The environment installs and the 10 images download.
- `test`: all 31 tests passed in 58 seconds. They cover count extraction, reply handling and retries (using a stand-in server), reports, the runner and the sandbox.
- `baseline`: all 160 runs finished (8 scripts, 10 images, 2 channel orders), 2 at a time. All 80 channels-last counts matched "Baseline results", and every count came from a table, not loose text.
- `generate` and `retry`: all 30 replies and 8 retries were collected.
- `evaluate`: ran all 38 replies, and every count came from a table.
- `sheet`: the user opened the page made from the real results.

**On the Windows PC**, use the user's `testing/` environment, which has the same main package versions as `eval/`. Do not use environments from their other repos, or install packages without asking. From `eval/`:

```bash
pixi run --no-install --manifest-path ../testing/pixi.toml python -m unittest test_counts test_generate test_report test_retry test_tasks
```

39 of these 40 pass every time. `test_levels`, which tests `speed_test.py` with a stand-in server, sometimes times out on this PC (about half of the runs on 1 January 2027). The cause is not known. Giving the stand-in's replies a `Content-Length` did not stop it. `test_tasks` is slow on this PC because the user's own `compress_indices` takes about 25 seconds in the `check_thousands` check: starting subshells is slow on Windows. It timed out once beside other work, so on 1 January 2027 the user agreed to raise that check's limit from 30 to 60 seconds. What counts as correct did not change. `test_runner` needs `bwrap`, so run it on the cluster. The new sandbox code for tasks (`run_task`, and the shared `run_sandboxed`) now works on the cluster: `tasks` ran all 20 replies.

### Speed test

**11GB Qwen with llama.cpp on the A100, 1 January 2027**, one run, 1,000 tokens per request:

| Requests at once | Tokens/s each | Tokens/s in total | Best-case wait for 15,000 tokens |
|---|---|---|---|
| 1 | 53.0 | 53.0 | 4.7 min |
| 2 | 44.5 | 89.0 | 5.6 min |
| 4 | 33.2 | 132.8 | 7.5 min |
| 8 | 21.1 | 169.0 | 11.8 min |
| 16 | 15.7 | 251.6 | 15.9 min |

- **16 at once gets through 4.7 times as much work as one at a time**, but each reply takes 3.4 times as long.
- **Estimated wait for a typical low-effort cell counting reply** (1,700 tokens): 32 s alone, 51 s with 4 at once and 108 s with 16. The 4-at-once figure is close to the 48 s median measured.
- **One request alone is about as fast as the published figures for an RTX 4080 or 3090** (52 and 49), and faster than an RTX 5060 Ti (33).

**Full-precision Qwen with vLLM on the A100, 1 January 2027**, one run, 1,000 tokens per request:

| Requests at once | Tokens/s each | Tokens/s in total | Best-case wait for 15,000 tokens |
|---|---|---|---|
| 1 | 28.7 | 28.7 | 8.7 min |
| 2 | 28.8 | 57.5 | 8.7 min |
| 4 | 28.1 | 112.2 | 8.9 min |
| 8 | 26.8 | 214.3 | 9.3 min |
| 16 | 24.9 | 397.9 | 10.0 min |
| 32 | 21.4 | 682.2 | 11.7 min |
| 64 | 16.8 | 850.7 | 14.9 min |

The last two rows are from a second run the same day.

- **Hardly any slowdown up to 16:** it gets through 13.9 times as much work as one at a time, and each reply takes 1.15 times as long.
- **It levels off after 32:** 32 at once does 23.8 times as much work (each reply 1.3 times as long), and 64 does 29.6 times (1.7 times as long). Going from 32 to 64 adds only 25%.
- **Against the 11GB file on llama.cpp:** slower for 1-4 requests at once, and faster for 8 or more (1.6 times as much work in total at 16).
- **Estimated wait for a 1,700-token reply:** 59 s alone, 68 s with 16 at once, 79 s with 32 and 101 s with 64.
- **Model and server both differ**, so this does not show how much comes from each.
- **Long replies:** vLLM had room for 318,743 tokens of context, so 16 requests can average about 19,900 tokens each, including the prompt. Some `xhigh` replies are longer, so 16 at once might have to wait for space. This has not been tested.

To run it, start `pixi run serve-qwen-11gb-16` from `llama/`, which takes 16 requests at once with up to 49,152 tokens each. It loads and runs on the A100. We estimate about 58GiB of memory, which has not been measured. Then from `eval/`:

```bash
pixi run speed --model qwen3.8-27b-3.2bit-low
```

- **Any ID for the running model will do.** Effort makes no difference, because every request generates the same number of tokens (1,000 by default).
- **It relies on `ignore_eos`** to stop replies ending early. This works with llama.cpp: no row was flagged for short replies. It also works with vLLM.
- **Queuing:** rows with more requests than the server has slots are marked. This only works for llama.cpp.
- **The estimated wait is a best case**, because generation slows down as a reply gets longer. It assumes a 15,000-token reply unless given `--reply`.
- **Cloud models are refused**, because requests cost money.
- **Results** are printed and saved in `results/speed/`, which git ignores.

### Coding tasks

To add one, make a folder in `eval/tasks/` and add it to `config.toml` as a scenario with `task = "tasks/<name>"`, plus `language = "bash"` if needed. `test_tasks.py` then checks that the reference passes every check. For a bug fix, it also checks that `broken.py` fails with a wrong answer, or with an error if the task is listed in `CRASHES`.

- **`check.py`** has functions named `check_*`. Each gets the imported solution, or its path for Bash. A failed `assert` counts as a wrong answer, and any other exception as an error.
- **Results are kept separate:** `solved` (passed everything), `silent` (wrong with no error), `error`, `timeout` and `no code`.
- **`{code}` in a prompt** becomes `broken.py` without its first line, which records the source.
- **`retry` skips tasks.** What a model may be told about hidden checks has not been decided.
- **Default runs include tasks:** `generate` asks for all scenarios unless given `--scenarios`.
- **Test the checks too:** 11 plausible mistakes were made in the first four reference solutions, and 35 in the next three. All were caught. Four correct solutions written differently were also accepted. Do the same for new tasks.
- **`scaling_fit`** is a simpler version of the user's script. Its reference gave the same results as the original on 200 random files.
- **`grow_cells`** works on label images, not polygons, and gives each pixel to its nearest nucleus. CellSurvey uses a watershed, which covered the same pixels but gave about 1% of them to a different cell. The table of areas, edges and neighbours is not in CellSurvey. It was added because growing alone is one scikit-image call.
- **Avoid rounding traps in checks:** a distance limit must not fall exactly on a pixel distance that is not a whole number.

Decisions to keep:

- **Sandbox:** `bwrap` gives scripts no network, no API keys and no access to the user's files. The runner stops if `bwrap` is missing. Do not add an unsandboxed fallback.
- **Links are not copied out of the sandbox**, because a script could point one at a private file.
- **Channel order:** `corrected.md` says channels come last, so failing on channels-first data is not a fault there. Judge channel order only on `specific.md` and `clarified.md`, and keep crashes separate from silent wrong counts.
- **Code choice:** the longest Python block in a reply is run. The number of blocks is recorded.
- **Wrong-model check:** see "Serving compressed models".
- **Finish reason is recorded**, so replies cut off by the token limit can be spotted.
- **Timing:** requests are sent 4 at a time, so saved times are not single-user speed.
- **Retries:** one retry per reply, with the original settings and seed. The model sees its visible reply and the traceback, but not its earlier reasoning. The project and environment paths are removed from the traceback.
- **Only errors on image 10, channels last, trigger a retry.** Silent wrong counts do not, because a user would get no error. Report those separately.
- **`generate --force` deletes the retry** of any reply it replaces.

### Possible change: one pixi workspace

Investigated 30 December 2026, **not done**. `serve` and `eval` could be two environments in the root `pixi.toml`, sharing one `pixi.lock`. The user has not decided whether to do this, so ask first.

- **Keep two environments either way.** Generated code should not run beside vLLM, and a vLLM upgrade should not change the scikit-image or NumPy versions behind the results.
- **Tested:** a combined version resolved in a temporary folder on the Windows PC, with the same packages as the two current lock files except for newer `anyio` and `typer`. It has not been installed, and no tasks were run from it.
- **How:** list two platforms under `[workspace]`, one with `cuda` and one without, both with `glibc = "2.28"`. Give each feature its own platform, dependencies, activation settings and tasks. Keep the `llguidance` override in the `serve` feature. Set `no-default-feature = true` on both environments, and do not put them in a shared solve group.
- **Evaluation tasks** would need `cwd = "eval"`, and would run from the project root. The Python scripts should not need changes.
- **Drawback:** `pixi update` would update both environments unless given `-e serve` or `-e eval`.
- **Afterwards:** delete `eval/pixi.toml` and `eval/pixi.lock`, update the commands in this file, reinstall on the cluster, and re-run `check`, `serve-test`, `test` and `baseline`. `kernels` may need repeating.
- **Timing:** Qwen replies have now been collected with the current setup. If this is done later, re-run `evaluate` and check that the counts do not change.

### Proposed next experiments

Suggested 30 December 2026. **Only `medium` effort has been agreed**, and it is done. Letting the model run its own code was agreed separately, see below.

- **Function lookup tool:** let the model ask for the real signature and documentation of a function in the installed libraries, or be told that it does not exist. No internet is needed. 7 of the 8 first-try crashes were wrong function names or misused `label()` calls. Tool calls work on llama.cpp, but have not been tested on vLLM. Wait for the results of letting the model run its own code, which may already fix most of these. Run lookups in the sandbox or the `eval` environment, never in vLLM's. Report the results separately, because the cloud baselines had no tools.
- **`medium` effort:** agreed, and replies collected for the 11GB file on 31 December. It takes only slightly longer than low, and was not clearly more reliable: slightly better at cell counting, worse on `csv_header`.
- **Up to three retries:** `retry.py` allows one. Two of the four scripts that still fail have a second error that the first one hid.

### Letting the model run its own code

Planned 1 January 2027, from `RECOMMENDATIONS.md`. The user gave the go-ahead the same day. **Built on 2 January 2027** in `tool_mode.py`, after the user agreed the design. It passes its tests on the Windows PC with made-up replies, but has not been run with the sandbox or a real model. The model runs code in the sandbox, sees the output and revises before its final answer. Three of the four `medium` failures on `csv_header` crash on the example in the prompt, so one run would have exposed them.

- **Tool calls work on llama.cpp:** on 2 January 2027, `tool_check.py` passed all 8 tries with the 11GB Qwen at low effort. The tool was called, the code arrived unchanged, the made-up result was used, and the model could see its earlier reasoning. **Run it on vLLM too** before using this mode there (`--model qwen3.8-27b-bf16-low`). If it fails, use a simple loop that runs the code block in each reply.
- **Never reveal the hidden checks**, their results or how many passed. The model's own runs use `script_harness.py`, and the sandbox holds only its script. A test checks this.
- **What the model is told:** the usual prompt, plus "You can use the `run_code` tool to test your code before you answer. Reply with the complete final code in a single code block." The tool's description gives the limits. For cell counting, it also says that `img` and `filename` are already defined. Both are in `tool_mode.py`, and **are fixed once replies exist**.
- **What it sees:** printed output, tables and errors, up to 6,000 characters per run. Figures are only counted. For cell counting, the code runs as a notebook cell on image 10.
- **Limits:** five runs per reply, 60 seconds each, and the same total of generated tokens as a single reply. A model that keeps asking for more runs is stopped, and counts as "no code".
- **Sandbox rules stay the same:** no network, no API keys, no unsandboxed fallback.
- **Every step is saved** under `steps` in the reply's `.json`: each message, the code it ran, what it was sent back, tokens and time.
- **Reported separately:** `-tools` is added to the model ID in file names and reports. `evaluate` and `tasks` now also show the median wait, median tokens and mean number of runs. `retry` skips these replies.
- **First test, agreed:** the 11GB Qwen at low and `medium` effort, on `specific`, `clarified` and all seven coding tasks, five replies each (90 replies). `medium` also needs 15 ordinary replies to the three harder tasks, to compare with. The main question is whether it also reduces silent errors. It may not, because a script that counts 3 cells gives no error.

With `serve-qwen-11gb` running (not the 16-slot version, whose 49,152 tokens per request may be too few), from `eval/`:

```bash
pixi run test    # expect 56 to pass
pixi run generate --tools --models qwen3.8-27b-3.2bit-low qwen3.8-27b-3.2bit-medium --scenarios specific clarified sacct array_ranges csv_header markdown_list delaunay scaling_fit grow_cells
pixi run generate --models qwen3.8-27b-3.2bit-medium --scenarios delaunay scaling_fit grow_cells
pixi run evaluate
pixi run tasks
```

### Agreed tasks from the user's repos

From reading seven public repos the user listed, 31 December 2026: `gpu-benchmark`, `cpu-profiling` and `IAClassLibrary` (github.com/djpbarry), and `CellSurvey`, `IDR-Training-Data`, `Data-Prospector` and `flag-qc` (github.com/FrancisCrickInstitute). **The user agreed the list the same day. Tasks 1, 2, 3, 5, 7, 8 and 9 are built, as `sacct`, `array_ranges`, `scaling_fit`, `grow_cells`, `csv_header`, `delaunay` and `markdown_list`.** Their LLM use is mostly small Python tools around image analysis and Slurm, bug fixes, tests, and documentation, plus Java in `IAClassLibrary`. Each task below can be checked automatically with tests the model does not see. For bug fixes, give the model the code from before the fix.

| # | Task | Source | Type |
|---|---|---|---|
| 1 | Parse `sacct` durations and memory, including days, missing units and per-CPU memory | `cpu-profiling/profiling/harvest_sacct.py` | Write |
| 2 | Bash function that turns indices into a Slurm array range (`0-3,7,9-10`) | `cpu-profiling/submit_all_jobs.sh` | Write |
| 3 | Fit time against image size, leaving out failed runs, and report GPU-hours per TB | `gpu-benchmark/fit_scaling.py` | Write |
| 4 | Image QC: saturation, dynamic range and background flatness on made-up images with known answers | `flag-qc/image_qc_prototype.py` | Write |
| 5 | Grow nuclei into cells that do not overlap, on made-up labels | `CellSurvey/cellsurvey/segmentation.py` | Write |
| 6 | Batch process the 10 images into one CSV, carrying on if a file is damaged | This project's images | Write |
| 7 | CSV header with fewer names than columns silently shifts every column | `cpu-profiling` commit `dc33116` | Fix |
| 8 | Delaunay graph crashes with 0-2 points or points in a line | `CellSurvey` commit `5fbb203` | Fix |
| 9 | Bulleted text runs together in a Markdown report | `Data-Prospector` commit `b8ac568` | Fix |
| 10 | Moving average is wrong at the end of the data, and the existing test expects the wrong value | `IAClassLibrary` `Smoother.java` | Fix, Java |

- **Task 10** is a likely bug in the user's current code. For 1, 2, 3, 4, 5 with a window of 1, `Smoother.smoothData` gives 5.0 for the last value. A centred average, as used at the start, would give 4.5. It affects the last `window` points of each series, `TrajectoryAnalysis` uses it, and `SmootherTest` expects 5.0. Found by reproducing the logic in Python, not by running the Java. The user has been told, and that repo has not been changed.
- **Task 10 also needs** Java and commons-math3 in the evaluation environment.
- **Building the rest:** see "Coding tasks". Tasks 4 and 6 may need input files, which the framework does not copy into the sandbox yet. Check each task's tests against the user's own code first. For fixes, the tests must fail on the old code and pass on the fixed code.
- **`IDR-Training-Data`** mostly needs a live OMERO server, so it is a poor source of tasks for a sandbox with no network.
- The repos are public, so a model could have seen the older ones in training.

### Not built yet

- Accuracy scoring against manual counts
- Checks that replies follow the instructions, apart from the filename, and a summary of consistency across repeats
- Anthropic support in `generate.py`. Mistral and DeepSeek use OpenAI-compatible APIs but are not configured or tested
- Tasks 4, 6 and 10 of the agreed list, and retries for tasks
- Slurm batch scripts
- The final report

The saved cloud baselines have one reply each, with only the code kept. They were collected with no web search or other tools, and no reasoning level set. A fair comparison needs them re-run with the same number of repeats.

## Existing code

Repo: https://github.com/FrancisCrickInstitute/introduction-to-image-analysis

It is a public training repo. Work on a branch or a separate copy, and do not push without the user's approval.

Relevant files:

- `Scripts/llm_notebook/fetch_responses.py`: sends each prompt to each model and saves the code to `responses/<scenario>_<model_id>.py`
- `Scripts/llm_notebook/build_notebooks.py`: runs the saved code in a notebook and extracts the cell count
- `Scripts/llm_notebook/config.toml`: lists models and scenarios
- `Scripts/llm_notebook/prompts/vague.md` and `specific.md`
- `Data/idr0028/003003-10.tif` to `003003-19.tif`: 10 images, each `(501, 667, 4)`, channels last. Channels are Hoechst, tubulin, actin, YAP/TAZ
- `Scripts/Jupyter/`: includes batch and 3D exercises with solutions, useful for harder tasks

Limitations of those scripts, which `eval/` replaces rather than edits:

- `fetch_responses.py` only knows the Anthropic, Mistral and DeepSeek URLs. Local models need a configurable base URL and no compulsory API key.
- Its request timeout is 180 seconds, which may be too short for a reasoning model.
- It saves one response per model, so results may be down to luck.
- It keeps only the first code block in a reply, and discards the rest of the reply.
- `build_notebooks.py` cannot read a count from an HTML table. Mistral Small 4 counted 24, but the notebook shows "-".
- Its instructions use a pixi environment called `intro-ia`, which the repo's `pixi.toml` does not define. It only defines `stardist`.

## Baseline results

These are cell counts from re-running the repo's saved `specific` responses on all 10 images with scikit-image 0.26.0. There is one response per model. **These are not ground truth.** They only show how the models compare with each other.

| Model | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | 22 | 21 | 20 | 30 | 32 | 29 | 22 | 9 | 23 | 36 |
| Claude Opus 5.5 | 22 | 21 | 20 | 30 | 32 | 29 | 22 | 9 | 23 | 36 |
| Claude Sonnet 5.5 | 23 | 21 | 20 | 31 | 32 | 30 | 22 | 10 | 24 | 38 |
| DeepSeek V4 Pro | 23 | 21 | 20 | 31 | 33 | 30 | 22 | 10 | 23 | 38 |
| DeepSeek Flash | 24 | 23 | 21 | 34 | 36 | 34 | 33 | 12 | 25 | 41 |
| Codestral | 24 | 23 | 21 | 34 | 36 | 34 | 33 | 12 | 25 | 41 |
| Mistral Small 4 | 24 | 23 | 21 | 34 | 36 | 34 | 33 | 12 | 25 | 41 |
| Mistral Large 4 | 3 | 5 | 8 | 13 | 230 | 8 | 14 | 2 | 6 | 8 |

The table above is for channels last, and was reproduced on the cluster by `pixi run baseline`. With channels first, the Claude and DeepSeek counts were unchanged. The others were:

| Model, channels first | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|
| Codestral | 7 | 7 | 8 | 5 | 5 | 10 | 11 | 1 | 3 | 5 |
| Mistral Small 4 | error | error | error | error | error | error | error | error | error | error |
| Mistral Large 4 | 24 | 23 | 21 | 34 | 36 | 34 | 33 | 11 | 25 | 41 |

What this showed:

- **One image is not enough.** The notebook only uses image 10, where most models look alike. Image 16 separates scripts that remove small objects (22) from those that do not (33).
- **Silent errors matter most.** Mistral Large 4 assumed channels come first and reported wrong counts with no error.
- **A plausible count can hide a bad result.** Mistral Small 4 gave a reasonable count, but its overlay was unusable.
- **Channel order is a good robustness test.** With channels first, Codestral gave wrong counts silently and Mistral Small 4 crashed. The Claude and DeepSeek scripts gave the same counts either way.

## Local model results

### User's check of image 10

30 December 2026, from looking at the contact sheet: **22-24 is a reasonable count for image 10**, and anything significantly higher is probably a segmentation error. This is a judgement made after seeing the models' counts, not a manual count, and it covers image 10 only.

Channels-last counts for image 10, including retries:

- **Cloud baselines:** 7 of 8 are within 22-24. Mistral Large 4 gave 3.
- **Qwen, low effort:** 8 of the 12 scripts that ran are within it. The others are `corrected` 02 (25), `corrected` 01 (18), and `clarified` 03 and 04 (3, wrong channel).
- **Qwen, `xhigh`:** 12 of the 14 that ran are within it. The others are the retries of `corrected` 03 and `specific` 01 (both 25).
- **The three scripts that gave 25 all gave 40 on image 16**, the highest there. None of them removes small objects, and all treat pixels that touch only at a corner as separate objects, so they may be counting specks or fragments. This has not been checked on the overlays.
- `corrected` 01 at low effort is called "plausible" below, but 18 is under this range.

### Qwen3.8 27B, full precision, low reasoning effort

30 December 2026. Five replies per prompt, so these are early signs only. Replies are in `eval/responses/`. Channels-last images:

| Prompt | Plausible counts | Ran, but badly wrong | Failed |
|---|---|---|---|
| `specific` | 5 | 0 | 0 |
| `clarified` | 1 | 2 | 2 |
| `corrected` | 4 | 0 | 1 |

"Plausible" means close to the cloud baselines, **not accurate**. On image 16, these scripts range from 22 to 40.

The causes of the crashes are confirmed by the error messages. The rest come from reading the code:

- **Failed:** `clarified` 01 and 05 call scikit-image functions that do not exist (`measure.centroid_of_label`, `measure.centroids`), only to draw the overlay. `corrected` 05 indexes the distance image wrongly in a watershed.
- **Badly wrong:** `clarified` 03 and 04 use `img[0]` as the nuclear channel. Both replies state the assumption, but the code does not check it.
- **Hidden faults:** `clarified` 04 replaces `filename` with "sample.tif". `corrected` 01 probably drops nuclei near the image edge (the `exclude_border` default of `peak_local_max`). `specific` 02 draws objects that it leaves out of the count. `specific` 01 and `corrected` 04 display four channels as RGBA, so YAP/TAZ acts as transparency.
- **Channel order:** of the 10 `specific` and `clarified` scripts, only `specific` 05 gave the same counts both ways.
- **Prompt detail:** all five `corrected` scripts chose the right channel. However, being told that nuclei touch led two of them to try a watershed, and both went wrong.
- **Speed:** about 28 tokens per second per request with 4 at once, the same as a single request. Replies were 1,237-2,412 tokens and took 45-87 seconds.

### Qwen3.8 27B, full precision, xhigh reasoning effort

30 December 2026. Same prompts, seeds and number of replies as low effort. Channels-last images, run on the cluster with `evaluate`:

| Prompt | Plausible counts | Ran, but badly wrong | Failed |
|---|---|---|---|
| `specific` | 2 | 0 | 3 (01, 04, 05) |
| `clarified` | 5 | 0 | 0 |
| `corrected` | 3 | 0 | 2 (03, 05) |

"Plausible" again means close to the cloud baselines, **not accurate**. On image 16, these scripts range from 24 to 37. The error messages confirm the causes below.

- **Failures are all wrong library calls**, and all stop the script before it counts anything:
  - `specific` 01: `threshold_otsu` imported from `scipy.ndimage.measurements`
  - `specific` 04: `binary_fill_holes` imported from `skimage.morphology`
  - `corrected` 03: `exposure.threshold_otsu`
  - `specific` 05 and `corrected` 05: `labels, n = label(mask)` without `return_num=True`. `corrected` 05 also passes the invalid `connectivity=8`
- **More reasoning did not catch them.** The reasoning repeats the wrong calls across several drafts, and sometimes declares them correct.
- **Channel order is much better.** All 10 `specific` and `clarified` scripts check the array shape. The 7 that run gave the same counts in both orders on all 10 images, against 1 of 10 at low effort. There were no silent channel mix-ups.
- **Overlays to check:** `specific` 03 probably tints the whole image, `clarified` 05 probably draws nuclei near-white instead of green, and `clarified` 02 shows only the nuclear channel.
- **Cost:** median 14,761 tokens and 538 seconds per reply, against 1,676 tokens and 60 seconds at low effort. The range was 8,891-29,728 tokens. All replies finished normally. Speed was about 27 tokens per second per request.

### Qwen3.8 27B, one retry with the error message

30 December 2026. All 8 failed scripts were sent back once, then run on the cluster with `evaluate`.

| Effort | Ran first time | Ran after a retry | Mean tokens per reply, with retries |
|---|---|---|---|
| Low | 12 of 15 (2 badly wrong) | 12 of 15 (2 badly wrong) | 2,032 |
| `xhigh` | 10 of 15 | 14 of 15 (none badly wrong) | 16,558 |

- **Low effort fixed 0 of 3.** `clarified` 01 and 05 replaced one function that does not exist with another (`measure.centroids_of_label`, `measure.center_of_mass`). `corrected` 05 fixed the reported error, but the next step adds a 3-value colour to 4-channel pixels, which fails.
- **`xhigh` fixed 4 of 5**, all with plausible counts. `corrected` 05 fixed `connectivity=8` but kept `labels, n = label(mask)`, which fails next.
- **Two of the four remaining failures are second errors that the first one hid**, so another retry might fix them.
- **Channel order:** after retries, all 10 `xhigh` scripts for `specific` and `clarified` gave the same counts in both orders on every image. Five of the 8 cloud baselines did, with one reply each.
- **Filename check:** right for every script that ran, except `clarified` 04 at low effort (0 of 10), which replaces `filename` with "sample.tif".
- **Image 16** now ranges from 24 to 40 at `xhigh`. The gap comes from how small objects are treated, so manual counts are needed to judge it.
- **`xhigh` retries were short:** 1,336-6,263 tokens, taking 49-225 seconds.

### Qwen3.8 27B, 3.2-bit (11GB file), xhigh reasoning effort

31 December 2026, with llama.cpp on the A100. Run on the cluster with `evaluate` and `tasks`. "Gave counts" means a count for all 10 channels-last images:

| Prompt | Gave counts first time | After a retry | At full precision |
|---|---|---|---|
| `specific` | 3 of 5 | 5 of 5 | 2, then 5 |
| `clarified` | 2 of 5 | 2 of 5 | 5, then 5 |
| `corrected` | 4 of 5 | 5 of 5 | 3, then 4 |
| **Total** | **9 of 15** | **12 of 15** | **10, then 14** |

- **Not clearly worse than full precision.** The gap is 2 replies in 15, which could be chance.
- **All 12 sets of counts are plausible**, meaning close to the cloud baselines, not accurate. Image 16 ranges from 23 to 40. On image 10, 9 of 12 are within the user's 22-24, and the other three gave 25 (and 40 on image 16, as at full precision).
- **No table, no error:** `clarified` 02 runs, but calls `display_markdown(md)` without `raw=True`, which shows nothing. The count appears only in the overlay title. It was not retried, because there was no error. A user would notice the missing table.
- **Two retries failed on a second error:** `clarified` 01 (missing NumPy import, then an array shape error in the overlay) and `clarified` 05 (`connectivity=8`, then `labels, n = label(...)` without `return_num=True`).
- **Other first-try failures, all fixed:** `ndimage.threshold_otsu`, `connectivity=3`, and `cv2`, which is not installed and which the prompt does not rule out.
- **Channel order:** the 7 `specific` and `clarified` scripts that gave counts gave the same ones in both orders on every image.
- **Coding tasks:** 20 of 20 solved first time, with no silent errors. These four tasks are too easy to separate models at `xhigh`, but may still separate low and `medium` effort. The full-precision model has only been given them at low effort.
- **Tokens, cell counting:** median 15,217 per first reply, and mean 21,332 with retries, against 14,761 and 16,558 at full precision.
- **Waiting time:** median 474 seconds for cell counting. By task, the medians were 370 (`array_ranges`), 716 (`markdown_list`), 785 (`sacct`) and 935 (`csv_header`). The longest took 1,297 seconds.
- **Speed:** 27-33 tokens per second per request with 4 at once. One request alone is quicker, at 53 (see "Speed test"). The wait comes from the number of reasoning tokens. The cluster's advantage is running requests in parallel.

### Qwen3.8 27B, 3.2-bit (11GB file), low and medium reasoning effort

Collected 31 December 2026, with the same server, prompts and seeds as `xhigh`. Retried and run on the cluster with `evaluate` and `tasks`, reported 1 January 2027.

**Cell counting**, channels-last images. Each cell is plausible / silently wrong / failed. "Plausible" means close to the cloud baselines, **not accurate**:

| Prompt | Low, first try | Low, after a retry | `medium`, first try | `medium`, after a retry |
|---|---|---|---|---|
| `specific` | 1 / 4 / 0 | 1 / 4 / 0 | 3 / 1 / 1 | 3 / 2 / 0 |
| `clarified` | 1 / 3 / 1 | 1 / 4 / 0 | 1 / 3 / 1 | 1 / 3 / 1 |
| `corrected` | 4 / 0 / 1 | 5 / 0 / 0 | 3 / 0 / 2 | 5 / 0 / 0 |
| **Total** | **6 / 7 / 2** | **7 / 8 / 0** | **7 / 4 / 4** | **9 / 5 / 1** |

- **All 13 silent errors come from `img[0]`**, which takes the first row of pixels instead of the nuclear channel. Confirmed by reading the first replies. Several state the assumption in a comment, but none checks it. Counts are 0-2, or the 3, 5, 8, 13, 230 (or 253) pattern.
- **A retry can turn a crash into a silent error.** This happened to `clarified` 03 at low effort and `specific` 04 at `medium`, which reports 0 cells on every image.
- **Of these three prompts, only `corrected` gives the layout**, and it also describes the nuclei. The `layout` prompt, tested later, shows that the layout is enough. See "the layout-only prompt" below.
- **Against full precision at low effort:** 8 silent errors against 2, and 1 of 5 plausible on `specific` against 5 of 5. Compression may cost more at low effort, but the samples are small and the server differs too.
- **Image 10:** 6 of 7 plausible scripts at low effort and 7 of 9 at `medium` are within the user's 22-24. The others gave 25.
- **Channel order:** of the 20 `specific` and `clarified` scripts, three gave the same counts both ways: `clarified` 05 at low, and `specific` 01 and 05 at `medium`.
- **Wrong filename in the table:** `specific` 02 at low, and `clarified` 01 and 02 and `specific` 05 at `medium`.
- **Mean tokens per reply, with retries:** 1,765 at low and 2,438 at `medium`, against 21,332 at `xhigh`.

**Coding tasks**, first tries only:

| Task | Low | `medium` | `xhigh` |
|---|---|---|---|
| `array_ranges`, `sacct`, `markdown_list` | 15 of 15 | 15 of 15 | 15 of 15 |
| `csv_header` | 5 of 5 | 1 of 5 | 5 of 5 |

- **`csv_header` at `medium`:** 02, 03 and 04 found the cause, but read the file with `header=None` and then drop the header row. pandas takes the number of columns from the first line, so this crashes on the example file in the prompt. 05 has no code. Running the fix once would have shown the error.
- **No silent errors** in any of the 60 replies. Low beating `medium` may be chance.

**Waiting times**, medians per first reply, with 4 requests at once:

| Task | Low | `medium` | `xhigh` |
|---|---|---|---|
| Cell counting (15 replies) | 48 s, 1,621 tokens | 55 s, 1,865 | 474 s, 15,217 |
| `array_ranges` (5) | 53 s, 1,772 | 60 s, 2,006 | 370 s, 11,940 |
| `sacct` (5) | 125 s, 4,213 | 155 s, 5,210 | 785 s, 25,080 |
| `markdown_list` (5) | 164 s, 5,433 | 203 s, 6,615 | 716 s, 16,987 |
| `csv_header` (5) | 296 s, 9,876 | 302 s, 10,129 | 935 s, 29,321 |

- **Low and `medium` are about 3-10 times quicker than `xhigh`**, and close to each other.
- **No reply was cut off by the token limit.**
- **One reply has no code:** `csv_header` 05 at `medium`. It never found the bug, reasoned in circles for 37,323 tokens (960 seconds), and stopped mid-sentence with an empty reply. Count it as a failure and do not request it again. It shows that a long wait can end with nothing.

### Qwen3.8 27B, full precision, low effort: coding tasks

1 January 2027, with vLLM on the A100, 4 requests at once, first tries only. The five failed replies have been read, and all are the model's own mistakes, not faults in our checks.

| Task | Solved | Silent | Error | Median wait | Median tokens |
|---|---|---|---|---|---|
| `array_ranges` | 4 of 5 | 1 | 0 | 53 s | 1,505 |
| `sacct` | 5 of 5 | 0 | 0 | 137 s | 3,840 |
| `markdown_list` | 4 of 5 | 0 | 1 | 180 s | 5,038 |
| `csv_header` | 5 of 5 | 0 | 0 | 234 s | 6,489 |
| `delaunay` | 4 of 5 | 0 | 1 | 97 s | 2,713 |
| `scaling_fit` | 5 of 5 | 0 | 0 | 147 s | 4,102 |
| `grow_cells` | 3 of 5 | 1 | 1 | 240 s | 6,690 |
| **Total** | **30 of 35** | **2** | **3** | | |

- **`array_ranges` 04 (silent):** turns a text variable into an array with `+=( )`, then prints only its first, empty element. It prints a blank line for any list.
- **`grow_cells` 04 (silent):** passes the nuclei to `distance_transform_edt` instead of the background, so nothing ever grows.
- **`grow_cells` 02 (error):** makes the same mistake, and also expects two results from `distance_transform_edt` without `return_indices=True`.
- **`markdown_list` 03 (error):** puts `(?m)` in the middle of a pattern, which Python 3.11 and later refuse. It crashes on any bulleted text.
- **`delaunay` 05 (error):** tests for a straight line with the default tolerance of `matrix_rank`, so a sloping line with rounding error is missed and still crashes.
- **Running the code once on a normal example would show the first four.** This supports letting the model run its own code. The fifth needs an unusual test case.
- **No sign that compression hurts here:** over all seven tasks at low effort, the 11GB file solved 32 of 35 and full precision 30 of 35 (Fisher's exact test, p = 0.71). Each had 2 silent errors.

### Qwen3.8 27B, 3.2-bit (11GB file), low effort: the three harder tasks

1 January 2027, with llama.cpp on the A100, 4 requests at once, first tries only. The failed replies have been read, and all are the model's own mistakes.

| Task | Solved | Silent | Error | Median wait | Median tokens |
|---|---|---|---|---|---|
| `delaunay` | 4 of 5 | 0 | 1 | 97 s | 3,340 |
| `scaling_fit` | 4 of 5 | 1 | 0 | 129 s | 4,153 |
| `grow_cells` | 4 of 5 | 1 | 0 | 266 s | 9,285 |

- **`scaling_fit` 02 (silent):** multiplies by bytes per voxel instead of dividing, so GPU-hours per TB is 16 times too high at 4 bytes per voxel. Everything else it returns is right. Running the code would not show this unless the model worked out the expected value for itself.
- **`grow_cells` 01 (silent):** passes each nucleus to `distance_transform_edt` instead of its background, as two full-precision replies did. Here the first nucleus fills all of the background. With both versions, 3 of 10 replies made this mistake.
- **`delaunay` 04 (error):** the same `matrix_rank` fault as full-precision `delaunay` 05.
- **Of the 8 low-effort failures from both versions,** one run on a normal example would show 5. The two `delaunay` faults and `scaling_fit` 02 would probably be missed.

### Qwen3.8 27B, 3.2-bit (11GB file): the layout-only prompt

2 January 2027, with llama.cpp on the A100. `layout.md` is `clarified.md` plus one line giving the array shape and channel order. Channels-last images, as plausible / silently wrong / failed:

| Effort | First try | After a retry | `clarified`, after a retry | Median wait |
|---|---|---|---|---|
| Low | 3 / 0 / 2 | 4 / 0 / 1 | 1 / 4 / 0 | 44 s |
| `medium` | 5 / 0 / 0 | 5 / 0 / 0 | 1 / 3 / 1 | 55 s |

- **The layout line is enough to stop the silent wrong counts:** 0 of 10, against 7 of 10 with `clarified` (Fisher's exact test, p = 0.003). All 10 replies use channel 0 of the last axis.
- **Crashes are still wrong library calls:** `ndimage.measure` (low 01) and `find_contours` from `skimage.segmentation` (low 04, fixed by the retry). The retry of low 01 then imports `threshold_otsu` from `skimage.measure`.
- **Invented filenames:** 4 of 10 scripts (02 and 03 at both efforts) replace `filename` with "cells.tif" or "image.tif", with no error. None of the 10 `corrected` scripts did. That prompt says `filename` is already defined, which may be why, but this has not been tested separately (p = 0.08 against all three other prompts).
- **Image 10:** 5 of 9 are within the user's 22-24. The other four gave 25, and 40 on image 16.

## What to build

This is the original specification. See "Not built yet" for what remains.

### 1. Local model support

Add an OpenAI-compatible provider with `base_url`, model name, sampling settings and timeout in the config. Existing cloud models must still work.

### 2. Repeated runs

Request each prompt 5-10 times per model. Save the full reply as well as the extracted code, with the model ID, quantisation, reasoning setting, sampling settings, token counts, time taken and date.

### 3. A corrected prompt

Keep `specific.md` unchanged as a test of handling ambiguity. Add a new scenario that fixes these problems:

- "Can you write a Python script to determine this?" does not refer to anything. It should ask for the cells to be counted.
- The notebook says the prompt gives the image dimensions and describes the nuclei, but it does neither. State that `img` is a NumPy array of shape `(501, 667, 4)` with channels last, and that nuclei are bright, roughly round or oval, on a dark background, with some touching.

### 4. A runner

Run each response on all 10 images, in both channel orders.

- Generated code is untrusted. Run each script in its own subprocess with a timeout and a temporary working directory, and give it copies of the images. Keep API keys out of its environment.
- Provide `img`, `filename` and a working `display`, as a notebook would. Use a non-interactive Matplotlib backend.
- Capture printed output, displayed tables (Markdown and HTML), figures, warnings and errors.
- Use a separate environment from vLLM. It needs scikit-image, SciPy, Matplotlib, pandas, IPython and `imagecodecs`. The images cannot be opened without `imagecodecs`.

### 5. Scoring

Report these separately, rather than as one overall score:

- Runs without errors
- Count error against the user's manual counts
- Same count in both channel orders
- Overlay is usable (needs a person to look, so produce a contact sheet)
- Follows the instructions: table columns, thresholding method, comments, short code
- Consistency across repeats
- Silent failures: runs cleanly but is badly wrong. Give these prominence

Do not use agreement between models as a substitute for manual counts.

### 6. Harder tasks

Counting nuclei is short and standard, so good models may all pass. Design the runner so that new tasks can be added easily, then add some from the user's real work: batch processing, 3D analysis, and debugging or editing existing code. The planned total is 20-30 tasks. Include some where Claude or DeepSeek writes the specification and the local model implements it, since that is the intended workflow.

## Done when

- One command evaluates a running local model, and the results appear beside the cloud baselines.
- Adding a model or task only needs a config change and, for a task, its prompt and checks.
- A short report, suitable for sharing with colleagues, says which kinds of task are safe to give a local model, which are not, and how much 4-bit quantisation costs in quality.
- The report compares quality and waiting time for each model and setting, with silent errors shown separately.
- The report says whether a 16GB or 24GB card would be enough, or that neither is worthwhile, and whether running models on the cluster is practical.

## Working with the user

What Claude may do without asking, must ask about and must never do is in the file below. `.claude/settings.json` enforces the parts that can be written as rules.

@WORKING_AGREEMENT.md

- They work in biology and computer science/ML, so standard Python and image analysis need no explanation.
- Say clearly what has been tested and what has not.
- Check package versions and model names online, as both change quickly.
- Check the cluster's rules before leaving a server running or using it for personal projects.
