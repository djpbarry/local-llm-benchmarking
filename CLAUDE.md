# Local LLM evaluation for coding and image analysis

## Goal

Find out whether open-weight models that could run on a home PC are good enough for small, well-specified coding and data analysis tasks. Claude or DeepSeek would still do the planning and broader work.

The aim is to **depend less on individual providers**, not to save money. The results will also inform the choice of GPU for a new home PC. The user does not want to spend thousands on a card, so 16GB or 24GB is the realistic range.

Two parts to build:

1. **Serving:** run open models with vLLM on one A100 on the user's work cluster.
2. **Evaluation:** send the same tasks to local and cloud models, run the code they return, and score it.

## Current state

- `pixi.toml` (supplied with this file) defines the vLLM environment and tasks. It has not yet been run on the cluster.
- The evaluation code does not exist yet. It should extend scripts in an existing repo (see "Existing code").

**Start here:** get `pixi run serve-test` working on the cluster, then build the evaluation.

## The user's setup

Confirmed from an interactive session on a GPU node, 29 December 2026:

| Item | Value |
|---|---|
| GPU | 1x NVIDIA A100-SXM4-80GB |
| Driver | 580.196.07, CUDA 13.0 |
| Compiler | GCC 14.2.0, from a cluster module |
| glibc | **2.28**, too old for some ready-made Python packages |
| Internet | The GPU node can reach huggingface.co |
| Home directory | 5GB quota, about 700MB free. **Never put environments, caches or models here** |
| `$SCRATCH` | Not set |
| uv, Apptainer, Singularity | Not on the PATH |
| Session | Many cluster Python modules and conda `base` were loaded |

The user manages Python environments with **pixi**. Give pixi instructions, not conda, venv or uv.

### Ask the user for

- The path to lab or project storage. Allow at least 100GB: about 9GB for the environment, 55GB for Qwen3.8 27B at full precision, plus other models.
- Which job scheduler the cluster uses. Slurm is assumed, not confirmed.
- Manual cell counts for the 10 test images. Nobody has supplied these yet, and accuracy cannot be scored without them.
- API keys for the cloud baselines, if these are to be re-run. The user should put them in a `.env` file, not in the chat.

## Serving

```bash
cd /path/to/lab/storage/llm-local          # folder containing pixi.toml
module purge
module load GCC/14.2.0                     # exact module name not confirmed
export PIXI_CACHE_DIR=$PWD/cache/pixi      # must be an absolute path

pixi install
pixi run check         # should name the A100
pixi run kernels       # one-off; repeat after every vLLM upgrade
pixi run serve-test    # Qwen/Qwen3-0.6B, proves that serving works
pixi run serve         # Qwen/Qwen3.8-27B
```

Test from the same node with `curl http://127.0.0.1:8000/v1/models`. The API is OpenAI-compatible, at `http://127.0.0.1:8000/v1/chat/completions`.

### What has been tested

On a Linux machine with no GPU:

- The environment installed with vLLM 0.36.0, PyTorch 2.14.0 (CUDA 13.0) and Python 3.12, using pixi's glibc 2.28 setting. Nothing had to be compiled.
- No program or library in the environment was found to need a glibc newer than 2.28.
- vLLM's server modules imported with the pinned `llguidance` 1.6.1, which also accepted a simple JSON schema.
- The options in the `serve` task exist in the vLLM 0.36.0 source.

Not tested: running on a system that really has glibc 2.28 (the test machine has 2.39), or anything that needs a GPU, including starting a server, loading a model and memory use.

### Known pitfalls

- **glibc 2.28:** `llguidance` 1.7.x, which vLLM 0.36 asks for, has no ready-made build for the cluster's glibc, so pixi would try to compile it with Rust. `pixi.toml` therefore pins it to 1.6.1, which is outside vLLM's declared range. It is used for structured output, such as forcing replies to match a JSON schema. If that misbehaves, suspect this pin first.
- **Keep `libc = "2.28"` in `pixi.toml`.** Raising it would let pixi install packages that fail on the cluster. Use the same setting for the evaluation environment. If a future upgrade starts compiling a package, look for an older version with a `manylinux_2_28` (or lower) wheel.
- **Module leakage:** cluster modules can put other Python packages on the path. `pixi.toml` clears `PYTHONPATH`, but still run `module purge` first.
- **Pixi warning:** newer versions report that `[system-requirements]` is deprecated. It still works in pixi 0.87.0.
- **Wrong package:** `pixi` on PyPI is an unrelated project. Do not `pip install pixi`.
- **Access:** keep `--host 127.0.0.1`. Other users on the same node can still reach the server, so add `--api-key` if that matters. Port 8000 may be in use on a shared node.
- **Thinking:** Qwen3.8 defaults to its highest reasoning effort (`xhigh`), which can be slow. `reasoning_effort` (`low`, `medium`) and `enable_thinking: false` can be passed through `chat_template_kwargs`. Record the setting with every result.

## Models to test

| Model | Why |
|---|---|
| Qwen3.8 27B (`Qwen/Qwen3.8-27B`) | Strong all-rounder for its size |
| Qwen 35B-A3B (3.6 or 4) | Mixture of experts, so it copes better with a 16GB card plus system RAM |
| Devstral Small 2 24B (Mistral) | Avoids swapping one dependency for another |
| Gemma 4 31B (Google) | Same reason |

Only the first ID has been checked. Look up the others on Hugging Face, along with the correct vLLM options for each. The reasoning and tool-call parsers in `pixi.toml` are specific to Qwen.

Test each model in two forms:

1. **Full precision**, or the highest that fits in 80GB, to see the model at its best.
2. **4-bit**, because that is what would run at home. Choose a format that suits an A100, such as AWQ or GPTQ. NVFP4 builds target newer Blackwell GPUs.

Quality should broadly carry over to a home PC if the same quantised files are used. Speed on an A100 will not.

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

Limitations to deal with:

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

What this showed:

- **One image is not enough.** The notebook only uses image 10, where most models look alike. Image 16 separates scripts that remove small objects (22) from those that do not (33).
- **Silent errors matter most.** Mistral Large 4 assumed channels come first and reported wrong counts with no error.
- **A plausible count can hide a bad result.** Mistral Small 4 gave a reasonable count, but its overlay was unusable.
- **Channel order is a good robustness test.** With channels first, Codestral gave wrong counts silently and Mistral Small 4 crashed. The Claude and DeepSeek scripts gave the same counts either way.

## What to build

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
- A short report says which kinds of task are safe to give a local model, which are not, and how much 4-bit quantisation costs in quality.
- The report says whether a 16GB or 24GB card would be enough, or that neither is worthwhile.

## Working with the user

- They work in biology and computer science/ML, so standard Python and image analysis need no explanation.
- Say clearly what has been tested and what has not.
- Check package versions and model names online, as both change quickly.
- Check the cluster's rules before leaving a server running or using it for personal projects.
