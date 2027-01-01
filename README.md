# Local LLM benchmarking

Are open-weight language models good enough, and quick enough, for small coding and data analysis tasks? This repo runs them on a single GPU, asks them to write code, runs that code and checks the results.

The aim is to depend less on individual AI providers, not to save money. We want to know:

- which kinds of task are safe to give an open model, and which are not
- how long you have to wait for a reply
- whether a 16GB or 24GB home graphics card is enough, or whether a shared cluster GPU makes more sense

**This is work in progress.** Results last updated 1 January 2027.

## How it works

1. **Serve** a model on an NVIDIA A100 (80GB), using vLLM for full-precision models and llama.cpp for the compressed files a home PC would use.
2. **Ask** it for five replies to each prompt, because a single reply could be down to luck.
3. **Run** the code it returns in a sandbox with no network access.
4. **Retry** once if a cell counting script crashes, by sending the error message back to the model.
5. **Check** the results, keeping crashes separate from wrong answers that give no error.

There are two kinds of task:

- **Cell counting:** count the nuclei in 10 fluorescence microscopy images, and draw the result. There are three versions of the prompt, from vague to detailed.
- **Coding tasks:** four short tasks based on real code, marked by tests that the model does not see.

## Findings so far

Only one open model, Qwen3.8 27B, has been tested so far, so these are early signs rather than firm conclusions.

### Cell counting

Each row covers 15 replies. "Plausible" means close to the counts from most of the cloud models. **It does not mean accurate**, because we do not have manual counts yet.

| Qwen3.8 27B version | Reasoning effort | Plausible first time | Plausible after one retry | Wrong with no error | Typical wait for first reply |
|---|---|---|---|---|---|
| Full precision (about 54GB) | Low | 10 of 15 | 10 of 15 | 2 | 1 min |
| Full precision (about 54GB) | Highest | 10 of 15 | 14 of 15 | 0 | 9 min |
| Compressed (11GB) | Low | not known yet | not known yet | not known yet | 48 s |
| Compressed (11GB) | Medium | not known yet | not known yet | not known yet | 55 s |
| Compressed (11GB) | Highest | 9 of 15 | 12 of 15 | 0 | 8 min |

- **More reasoning made the model more reliable, but about nine times slower.** At full precision, its main benefits were fixing crashes after seeing the error, and checking the image layout instead of guessing it.
- **Compressing the model to 11GB did not clearly make it worse.** The gap is 2 replies in 15, which could be chance.
- **Most crashes came from misused library functions**, including some that do not exist.

### Coding tasks

Results are for the 11GB version at the highest reasoning effort, with five replies per task and no retries. Waits are medians.

| Task | Solved | Wait: low effort | Wait: medium | Wait: highest |
|---|---|---|---|---|
| Write a Bash function that shortens a list of job numbers (`array_ranges`) | 5 of 5 | 53 s | 60 s | 6 min |
| Read times and memory from Slurm job records (`sacct`) | 5 of 5 | 2 min | 3 min | 13 min |
| Fix bullet points that run together in a report (`markdown_list`) | 5 of 5 | 3 min | 3 min | 12 min |
| Fix a CSV reader that silently shifts columns (`csv_header`) | 5 of 5 | 5 min | 5 min | 16 min |

- **All 20 replies were correct**, so harder tasks are needed to find the model's limits.
- **Low and medium effort have not been marked yet**, so we only know that they are quicker.
- **A long wait can end with nothing.** One medium-effort reply to `csv_header` took 16 minutes and contained no code.

### Cloud models, for comparison

These are cell counts for two of the 10 images, from one saved reply per model. "Layout" refers to whether the colour channels come last or first in the image file, which the prompt does not say.

| Model | Image 10 | Image 16 | Same counts with either layout? |
|---|---|---|---|
| Claude Haiku 5.5 | 22 | 22 | Yes |
| Claude Opus 5.5 | 22 | 22 | Yes |
| Claude Sonnet 5.5 | 23 | 22 | Yes |
| DeepSeek V4 Pro | 23 | 22 | Yes |
| DeepSeek Flash | 24 | 33 | Yes |
| Codestral | 24 | 33 | No: wrong counts, no error |
| Mistral Small 4 | 24 | 33 | No: crashed |
| Mistral Large 4 | 3 | 14 | No: wrong on the original images, with no error |

- **Testing on one image is not enough.** Most models agree on image 10 but not on image 16, where the count depends on whether small objects are removed.
- **Wrong answers with no error are the biggest risk**, because nothing tells the user to check. Cloud models produce them too.

### What to bear in mind

- **Small samples:** with 15 replies per setting, only large differences mean much.
- **Waiting times** were measured on an A100 with up to four requests running at once. A home card will differ.
- **The cloud comparison is not like for like:** those models had one reply each, and were not given a retry or the coding tasks.

## Still to come

- Quality at low and medium effort, which are about 3-10 times quicker than the highest
- How many requests one A100 can handle at once
- Other models: Qwen4 35B-A3B and Muse Glimmer 1.5 30B
- Accuracy against manual cell counts
- Harder coding tasks

## Running it

You need Linux, [pixi](https://pixi.sh) and, for the settings used here, an NVIDIA GPU with 80GB of memory. The sandbox also needs `bwrap` (bubblewrap).

Start a model server, here the 11GB version of Qwen3.8 27B:

```bash
cd llama
pixi run serve-qwen-11gb
```

Then, in a second terminal on the same machine:

```bash
cd eval
pixi run test                                         # check the setup
pixi run generate --models qwen3.8-27b-3.2bit-medium  # ask for replies
pixi run retry --models qwen3.8-27b-3.2bit-medium     # one more try for crashed scripts
pixi run evaluate                                     # cell counting results
pixi run tasks                                        # coding task results
```

Replies that are already saved in `eval/responses/` are not requested again. Models and tasks are listed in `eval/config.toml`.

**Code written by the models is untrusted.** Do not run the files in `eval/responses/` or `eval/baseline_responses/` directly. The commands above run them in the sandbox.

## What is in the repo

| Path | Contents |
|---|---|
| `pixi.toml` | vLLM server for full-precision models |
| `llama/` | llama.cpp server for compressed models |
| `eval/` | Prompts, tasks, saved replies, and the code that runs and checks them |
| `testing/` | Environment for running some of the tests on Windows |
| `CLAUDE.md` | Detailed notes, full results and plans |
| `WORKING_AGREEMENT.md` | What the AI coding assistant may do in this repo |

The images and cloud model replies come from the Francis Crick Institute's [Introduction to Image Analysis](https://github.com/FrancisCrickInstitute/introduction-to-image-analysis) course.
