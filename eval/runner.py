"""Run saved responses on every image, each in its own process.

This gives a timeout, a temporary folder and an environment without API keys.
It is NOT a sandbox: a script can still use the network and read or change
your files. Do not use it on new model output until isolation is added.
"""

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from counts import extract_count

HERE = Path(__file__).resolve().parent
ORDERS = ("channels_last", "channels_first")


def clean_env(workdir):
    return {
        "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
        "HOME": str(workdir),
        "TMPDIR": str(workdir),
        "IPYTHONDIR": str(workdir / ".ipython"),
        "MPLCONFIGDIR": str(workdir / ".matplotlib"),
        "MPLBACKEND": "Agg",
        "LANG": "C.UTF-8",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
    }


def run_one(response, image, order, out_dir, timeout):
    """Run one response on one image and return a record of what happened."""
    out_dir = Path(out_dir)
    record = {
        "response": Path(response).stem, "image": Path(image).stem, "order": order,
        "status": None, "error": None, "count": None, "count_source": None,
    }
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="llm-eval-", ignore_cleanup_errors=True) as tmp:
        workdir = Path(tmp)
        shutil.copy(response, workdir / "response.py")
        shutil.copy(image, workdir / Path(image).name)
        with open(workdir / "process.log", "wb") as log:
            process = subprocess.Popen(
                [sys.executable, "-I", str(HERE / "harness.py"), tmp, Path(image).name, order],
                cwd=workdir, env=clean_env(workdir), stdin=subprocess.DEVNULL,
                stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
            )
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                record["status"] = "timeout"
            finally:
                try:  # also stops anything the script left running
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()

        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True)
        shutil.copy(workdir / "process.log", out_dir)
        if (workdir / "_out").is_dir():
            shutil.copytree(workdir / "_out", out_dir, dirs_exist_ok=True)

    record["seconds"] = round(time.monotonic() - start, 1)
    output_file = out_dir / "output.json"
    if record["status"] == "timeout":
        record["error"] = f"stopped after {timeout}s"
    elif not output_file.exists():
        log_text = (out_dir / "process.log").read_text(errors="replace").strip()
        record["status"] = "crash"
        record["error"] = f"exit code {process.returncode}: {log_text[-300:]}"
    else:
        output = json.loads(output_file.read_text(encoding="utf-8"))
        record["status"] = "error" if output["error"] else "ok"
        record["error"] = output["error"]
        record["figure_error"] = output["figure_error"]
        record["n_figures"] = output["n_figures"]
        if record["status"] == "ok":
            record["count"], record["count_source"] = extract_count(
                output["stdout"], output["displays"]
            )
    return record


def run_all(responses, images, results_dir, orders=ORDERS, timeout=180, workers=None):
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    workers = workers or len(os.sched_getaffinity(0))
    jobs = [(r, i, o) for r in responses for i in images for o in orders]
    print(f"{len(jobs)} runs, {workers} at a time")

    def work(job):
        response, image, order = job
        out_dir = results_dir / Path(response).stem / f"{Path(image).stem}_{order}"
        return run_one(response, image, order, out_dir, timeout)

    records = []
    with ThreadPoolExecutor(workers) as pool, open(results_dir / "runs.jsonl", "w") as log:
        for record in pool.map(work, jobs):
            records.append(record)
            log.write(json.dumps(record) + "\n")
            log.flush()
            if len(records) % 20 == 0:
                print(f"  {len(records)}/{len(jobs)} done", flush=True)
    return records
