"""Run one task's checks on ONE solution. Started by runner.py, inside the sandbox.

Usage: python task_harness.py <workdir>

<workdir> holds check.py and solution.py or solution.sh. Each function in
check.py whose name starts with "check_" is called with the imported solution
(Python) or its path (Bash). A failed assertion is a wrong answer. Any other
exception is an error, which a person using the code would notice.
"""

import importlib.util
import json
import os
import sys
import traceback
from pathlib import Path

GIB = 1024**3


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


def main():
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (16 * GIB, 16 * GIB))  # memory
        resource.setrlimit(resource.RLIMIT_FSIZE, (GIB, GIB))  # size of any one file
    except ImportError:  # Windows, where only our own reference solutions are run
        pass

    workdir = Path(sys.argv[1]).resolve()
    os.chdir(workdir)
    out_dir = workdir / "_out"
    out_dir.mkdir()
    checks = {
        name: function for name, function in vars(load(workdir / "check.py")).items()
        if name.startswith("check_")
    }
    output = {"error": None, "traceback": None, "checks": dict.fromkeys(checks)}

    def save():  # after every check, so that a timeout does not lose the earlier ones
        (out_dir / "output.json").write_text(json.dumps(output), encoding="utf-8")

    save()
    solution = next(workdir.glob("solution.*"))
    sys.argv = [solution.name]
    try:
        if solution.suffix == ".py":
            solution = load(solution)
    except BaseException as exc:  # noqa: BLE001 - includes a script that calls sys.exit()
        output["error"] = f"{type(exc).__name__}: {exc}"
        output["traceback"] = traceback.format_exc()
        save()
        return
    for name, check in checks.items():
        try:
            check(solution)
            output["checks"][name] = {"status": "pass", "detail": None}
        except AssertionError as exc:
            output["checks"][name] = {"status": "wrong", "detail": str(exc)}
        except BaseException as exc:  # noqa: BLE001
            output["checks"][name] = {"status": "error", "detail": f"{type(exc).__name__}: {exc}"}
        save()


if __name__ == "__main__":
    main()
