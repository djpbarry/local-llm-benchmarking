# Local LLM benchmarking

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg?style=plastic)](https://www.python.org/downloads/release/python-3120/) [![Pixi](https://img.shields.io/badge/environments-pixi-yellow.svg?style=plastic)](https://pixi.sh) ![Platform: Linux](https://img.shields.io/badge/platform-linux-lightgrey.svg?style=plastic) ![Commit activity](https://img.shields.io/github/commit-activity/y/djpbarry/local-llm-benchmarking?style=plastic) [![License](https://img.shields.io/github/license/djpbarry/local-llm-benchmarking?color=green&style=plastic)](LICENSE)

Are open-weight language models good enough, and quick enough, for small coding and data analysis tasks? This repo runs them on a single GPU, asks them to write code, runs that code and checks the results.

The aim is to depend less on individual AI providers, not to save money. We want to know:

- which kinds of task are safe to give an open model, and which are not
- how long you have to wait for a reply
- whether a 16GB or 24GB home graphics card is enough, or whether a shared cluster GPU makes more sense

**This is work in progress.** Results last updated 2 January 2027.

## How it works

1. **Serve** a model on an NVIDIA A100 (80GB), using vLLM for full-precision models and llama.cpp for the compressed files a home PC would use.
2. **Ask** it for five replies to each prompt, because a single reply could be down to luck.
3. **Run** the code it returns in a sandbox with no network access.
4. **Retry** once if a cell counting script crashes, by sending the error message back to the model.
5. **Check** the results, keeping crashes separate from wrong answers that give no error.

There are two kinds of task:

- **Cell counting:** count the nuclei in 10 fluorescence microscopy images, and draw the result. There are four versions of the prompt, from vague to detailed.
- **Coding tasks:** seven short tasks based on real code, marked by tests that the model does not see.

## Findings so far

Only one open model, Qwen3.8 27B, has been tested so far, so these are early signs rather than firm conclusions.

### Cell counting

Each row covers 15 replies, five to each of three prompts. "Plausible" means close to the counts from most of the cloud models. **It does not mean accurate**, because we do not have manual counts yet.

| Qwen3.8 27B version | Reasoning effort | Plausible first time | Plausible after one retry | Wrong with no error, after retry | Typical wait for first reply |
|---|---|---|---|---|---|
| Full precision (about 54GB) | Low | 10 of 15 | 10 of 15 | 2 | 1 min |
| Full precision (about 54GB) | Highest | 10 of 15 | 14 of 15 | 0 | 9 min |
| Compressed (11GB) | Low | 6 of 15 | 7 of 15 | **8** | 48 s |
| Compressed (11GB) | Medium | 7 of 15 | 9 of 15 | **5** | 55 s |
| Compressed (11GB) | Highest | 9 of 15 | 12 of 15 | 0 | 8 min |

The quick settings went wrong when the prompt left something out. Two of those prompts are vague: they do not say how the image array is laid out. The precise one does, and also describes the nuclei. We then tested a fourth prompt, which adds one line to a vague one:

> `img` has shape `(501, 667, 4)`. The channels are the last axis, in the order listed above.

For the 11GB version, after one retry:

| Reasoning effort | Vague: plausible | Vague: wrong with no error | Vague plus one line: plausible | Vague plus one line: wrong with no error | Precise: plausible |
|---|---|---|---|---|---|
| Low | 2 of 10 | **8 of 10** | 4 of 5 | 0 of 5 | 5 of 5 |
| Medium | 4 of 10 | **5 of 10** | 5 of 5 | 0 of 5 | 5 of 5 |
| Highest | 7 of 10 | 0 of 10 | not tested | not tested | 5 of 5 |

![Bar charts of cell counting results after one retry, and the typical wait, for each version and effort level](plots/quality.png)

- **Always state the array's shape and the order of its axes.** In this small test, that one line was enough to stop the silent wrong counts, at no cost in waiting time.
- **Say which variables already exist, too.** With the extra line, 4 of 10 scripts still replaced the real filename with an invented one, such as "cells.tif". None did with the precise prompt, which says that `filename` is already defined.
- **With a precise prompt, the quick settings did as well as the slowest one**, in about a tenth of the time.
- **With a vague prompt, they often guessed wrong and gave no error.** All 13 wrong scripts took a slice of the wrong part of the image. At the highest effort, scripts usually checked the layout first.
- **Compression may matter more at low effort.** At the highest effort, the 11GB version was not clearly worse than full precision. At low effort it had 8 silent errors against 2, but the samples are small and the two versions ran on different server software.
- **Most crashes came from misused library functions**, including some that do not exist.

### Coding tasks

There were five replies per task and no retries. Each cell shows how many were solved and the median wait. A dash means not tested yet.

| Task | Full precision, low effort | 11GB, low effort | 11GB, medium | 11GB, highest |
|---|---|---|---|---|
| Write a Bash function that shortens a list of job numbers (`array_ranges`) | 4 of 5, 53 s | 5 of 5, 53 s | 5 of 5, 60 s | 5 of 5, 6 min |
| Read times and memory from Slurm job records (`sacct`) | 5 of 5, 2 min | 5 of 5, 2 min | 5 of 5, 3 min | 5 of 5, 13 min |
| Fix bullet points that run together in a report (`markdown_list`) | 4 of 5, 3 min | 5 of 5, 3 min | 5 of 5, 3 min | 5 of 5, 12 min |
| Fix a CSV reader that silently shifts columns (`csv_header`) | 5 of 5, 4 min | 5 of 5, 5 min | **1 of 5**, 5 min | 5 of 5, 16 min |
| Fix code that crashes when linking a few cells, or cells in a line (`delaunay`) | 4 of 5, 97 s | 4 of 5, 97 s | - | - |
| Fit running time against image size from messy results (`scaling_fit`) | 5 of 5, 2 min | 4 of 5, 2 min | - | - |
| Grow nuclei into cells and measure them (`grow_cells`) | 3 of 5, 4 min | 4 of 5, 4 min | - | - |

- **At low effort, the 11GB version solved 32 of 35 and full precision 30 of 35.** That gap could easily be chance, so there is no sign that compression hurts on these tasks.
- **Each version gave two wrong results with no error.** The hardest to spot was a running cost 16 times too high, because the code multiplied where it should have divided. The others printed a blank line, never grew the nuclei, or let one cell fill the whole background.
- **Most of these mistakes are easy to catch.** Running the code once on a normal example would have shown five of the eight failures, but probably not the wrong cost.
- **Medium effort, on the 11GB version, solved 16 of 20.** Three of its CSV fixes found the cause of the bug, but crash on the example file in the prompt. This may be bad luck, as low effort did better.
- **A long wait can end with nothing.** One medium-effort reply to `csv_header` took 16 minutes and contained no code.

### Several requests at once

A shared GPU can work on many requests at the same time. We measured two versions on the A100, once each. Waits are estimates for a typical low-effort cell counting reply (1,700 tokens) and a typical reply at the highest effort (15,000 tokens). Long replies may take longer than this.

**Full precision, using vLLM:**

| Requests at once | Tokens per second, each | Tokens per second, total | Wait: low effort | Wait: highest effort |
|---|---|---|---|---|
| 1 | 29 | 29 | 59 s | 9 min |
| 2 | 29 | 58 | 59 s | 9 min |
| 4 | 28 | 112 | 60 s | 9 min |
| 8 | 27 | 214 | 63 s | 9 min |
| 16 | 25 | 398 | 68 s | 10 min |
| 32 | 21 | 682 | 79 s | 12 min |
| 64 | 17 | 851 | 101 s | 15 min |

**Compressed (11GB), using llama.cpp:**

| Requests at once | Tokens per second, each | Tokens per second, total | Wait: low effort | Wait: highest effort |
|---|---|---|---|---|
| 1 | 53 | 53 | 32 s | 5 min |
| 2 | 45 | 89 | 38 s | 6 min |
| 4 | 33 | 133 | 51 s | 8 min |
| 8 | 21 | 169 | 81 s | 12 min |
| 16 | 16 | 252 | 108 s | 16 min |

![Line charts of tokens per second for each request and in total, with 1 to 64 requests at once](plots/speed.png)

- **For a shared GPU, full precision with vLLM is the better choice.** With 16 requests at once, it gets through 14 times as much work as one at a time, and each reply takes only 15% longer. With 64, it gets through 30 times as much, and each reply takes 70% longer.
- **The compressed version is quicker for one to four requests**, but slows down much more. With 16 at once, each reply takes about three times as long.
- **We cannot say how much of this is due to the server software**, because the two versions also differ in precision.
- **For one request at a time, the A100 is no faster than a good home card.** [Published speeds](https://byteshape.com/blogs/Qwen3.8-27B/) for the same file are 33 tokens per second on an RTX 5060 Ti 16GB, 49 on an RTX 3090 and 68 on an RTX 4090.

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
- **Waiting times** in the cell counting and coding tables were measured on an A100 with up to four requests running at once. For the 11GB version, each request ran at about 33 tokens per second. That is also the [published speed](https://byteshape.com/blogs/Qwen3.8-27B/) for the same file on an RTX 5060 Ti 16GB, so a 16GB card might give similar waits **for one request at a time**. This is an estimate, not a measurement. It ignores the time to read long prompts, and memory would be tight on 16GB, especially at the highest effort.
- **The cloud comparison is not like for like:** those models had one reply each, and were not given a retry or the coding tasks.

## Still to come

- Whether the quick settings do better when the model can run its own code before answering
- Other models: Qwen4 35B-A3B and Muse Glimmer 1.5 30B
- A cloud model on the same coding tasks, if the cost is agreed
- Accuracy against manual cell counts
- Whether long replies slow vLLM down more when there are many at once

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
pixi run generate --models qwen3.8-27b-3.2bit-medium  # ask for replies (add --tools to let it run its own code)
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
| `plots/` | The plots above, and the script that draws them |
| `testing/` | Environment for running some of the tests on Windows |
| `CLAUDE.md` | Detailed notes, full results and plans |
| `WORKING_AGREEMENT.md` | What the AI coding assistant may do in this repo |

The images and cloud model replies come from the Francis Crick Institute's [Introduction to Image Analysis](https://github.com/FrancisCrickInstitute/introduction-to-image-analysis) course.
