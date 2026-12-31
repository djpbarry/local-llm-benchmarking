import shutil
import subprocess

# Load the function first, ignoring anything the file prints, then call it
CALL = 'file=$1; shift; call_args=("$@"); set --; source "$file" >/dev/null; compress_indices "${call_args[@]}"'


def same(path, numbers, want):
    command = [shutil.which("bash"), "-c", CALL, "bash", path.name] + [str(n) for n in numbers]
    result = subprocess.run(command, cwd=path.parent, capture_output=True, text=True, timeout=30)
    if result.returncode or result.stderr:
        raise RuntimeError(f"exit code {result.returncode}: {result.stderr.strip()[-500:]}")
    got = result.stdout.strip()
    shown = " ".join(str(n) for n in numbers[:12])
    assert got == want, f"{shown} gave {got[:100]!r}, not {want[:100]!r}"


def check_example(path):
    same(path, [0, 1, 2, 3, 7, 9, 10], "0-3,7,9-10")


def check_single(path):
    same(path, [5], "5")
    same(path, [0], "0")


def check_none(path):
    same(path, [], "")


def check_pair(path):
    same(path, [0, 1], "0-1")


def check_no_runs(path):
    same(path, [1, 3, 5, 100], "1,3,5,100")


def check_single_after_run(path):
    same(path, [8, 9, 10, 11, 20], "8-11,20")


def check_thousands(path):
    same(path, range(3000), "0-2999")
    same(path, range(0, 600, 2), ",".join(str(n) for n in range(0, 600, 2)))
