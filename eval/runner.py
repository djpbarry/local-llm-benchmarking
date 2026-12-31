"""Run saved responses on every image, each in its own bubblewrap (bwrap) sandbox.

A script sees only system libraries, this Python environment and its own
temporary folder. It has no network, no API keys and no access to your files.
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

from counts import extract_count, filename_in_table

HERE = Path(__file__).resolve().parent
ORDERS = ("channels_last", "channels_first")


SANDBOX_ENV = {
    "PATH": f"{sys.prefix}/bin:/usr/bin:/bin",
    "HOME": "/work",
    "TMPDIR": "/tmp",
    "IPYTHONDIR": "/work/.ipython",
    "MPLCONFIGDIR": "/work/.matplotlib",
    "MPLBACKEND": "Agg",
    "LANG": "C.UTF-8",
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
}


def sandbox_command(workdir, harness="harness.py"):
    """Everything not listed here does not exist inside the sandbox."""
    bwrap = shutil.which("bwrap")
    if not bwrap:
        raise SystemExit("bwrap not found on this node; refusing to run without a sandbox")
    command = [
        bwrap, "--unshare-all", "--die-with-parent", "--new-session",
        "--ro-bind", "/usr", "/usr", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
    ]
    for path in ("/bin", "/lib", "/lib64"):
        if os.path.islink(path):
            command += ["--symlink", os.readlink(path), path]
        elif os.path.isdir(path):
            command += ["--ro-bind", path, path]
    return command + [
        "--ro-bind", sys.prefix, sys.prefix,
        "--ro-bind", str(HERE / harness), "/harness.py",
        "--bind", str(workdir), "/work", "--chdir", "/work",
    ]


def copy_outputs(source, destination):
    """Copy plain files only: a link made by a script could point at your files."""
    if source.is_symlink() or not source.is_dir():
        return
    for path in source.iterdir():
        if path.is_file() and not path.is_symlink():
            shutil.copy(path, destination / path.name)


def run_sandboxed(workdir, args, log_path, timeout, harness="harness.py"):
    """Run a harness in the sandbox. Return its exit code, or None if it timed out."""
    timed_out = False
    with open(log_path, "wb") as log:
        process = subprocess.Popen(
            sandbox_command(workdir, harness)
            + [f"{sys.prefix}/bin/python", "-I", "/harness.py", "/work", *args],
            env=SANDBOX_ENV, stdin=subprocess.DEVNULL,
            stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
        )
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            try:  # bwrap then stops everything inside the sandbox
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
    return None if timed_out else process.returncode


def run_one(response, image, order, out_dir, timeout):
    """Run one response on one image and return a record of what happened."""
    out_dir = Path(out_dir)
    record = {
        "response": Path(response).stem, "image": Path(image).stem, "order": order,
        "status": None, "error": None, "count": None, "count_source": None,
    }
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="llm-eval-", ignore_cleanup_errors=True) as tmp:
        workdir = Path(tmp)
        shutil.copy(response, workdir / "response.py")
        shutil.copy(image, workdir / Path(image).name)
        exit_code = run_sandboxed(
            workdir, [Path(image).name, order], out_dir / "process.log", timeout
        )
        copy_outputs(workdir / "_out", out_dir)

    record["seconds"] = round(time.monotonic() - start, 1)
    output_file = out_dir / "output.json"
    if exit_code is None:
        record["status"] = "timeout"
        record["error"] = f"stopped after {timeout}s"
    elif not output_file.exists():
        log_text = (out_dir / "process.log").read_text(errors="replace").strip()
        record["status"] = "crash"
        record["error"] = f"exit code {exit_code}: {log_text[-300:]}"
    else:
        output = json.loads(output_file.read_text(encoding="utf-8"))
        record["status"] = "error" if output["error"] else "ok"
        record["error"] = output["error"]
        record["traceback"] = output["traceback"]
        record["figure_error"] = output["figure_error"]
        record["n_figures"] = output["n_figures"]
        if record["status"] == "ok":
            record["count"], record["count_source"] = extract_count(
                output["stdout"], output["displays"]
            )
            record["filename_ok"] = filename_in_table(
                output["stdout"], output["displays"], Path(image).name
            )
    return record


def prepare_task(solution, task_dir, workdir):
    """Put one solution and its task's hidden checks in an empty folder."""
    solution = Path(solution)
    shutil.copy(solution, workdir / f"solution{solution.suffix}")
    shutil.copy(Path(task_dir) / "check.py", workdir / "check.py")


def run_task(solution, task_dir, out_dir, timeout=120):
    """Run a task's hidden checks on one solution and return a record of what happened."""
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    record = {"response": Path(solution).stem, "task": Path(task_dir).name}
    with tempfile.TemporaryDirectory(prefix="llm-eval-", ignore_cleanup_errors=True) as tmp:
        prepare_task(solution, task_dir, Path(tmp))
        exit_code = run_sandboxed(
            Path(tmp), [], out_dir / "process.log", timeout, harness="task_harness.py"
        )
        copy_outputs(Path(tmp) / "_out", out_dir)
    output = {"error": None, "traceback": None, "checks": {}}
    if (out_dir / "output.json").exists():
        output = json.loads((out_dir / "output.json").read_text(encoding="utf-8"))
    if exit_code is None:
        return record | output | {"status": "timeout", "error": f"stopped after {timeout}s"}
    if output["error"]:
        return record | output | {"status": "error"}
    if not output["checks"] or None in output["checks"].values():  # stopped part-way through
        log_text = (out_dir / "process.log").read_text(errors="replace").strip()
        return record | output | {
            "status": "crash", "error": f"exit code {exit_code}: {log_text[-300:]}",
        }
    return record | output | {"status": "ok"}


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
