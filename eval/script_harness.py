"""Run ONE script that a model wants to try. Started by tool_mode.py, inside the sandbox.

Usage: python script_harness.py <workdir>

<workdir> holds script.py or script.sh and nothing else. Its output goes straight
to ours, as it would in a terminal.
"""

import subprocess
import sys
from pathlib import Path

GIB = 1024**3


def main():
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (16 * GIB, 16 * GIB))  # memory
        # Size of any one file, including the log that the output goes to
        resource.setrlimit(resource.RLIMIT_FSIZE, (100 * 1024**2, 100 * 1024**2))
    except ImportError:  # Windows, where only our own test scripts are run
        pass

    workdir = Path(sys.argv[1]).resolve()
    script = next(workdir.glob("script.*"))
    # -u: output is not lost if the script has to be stopped
    command = [sys.executable, "-u"] if script.suffix == ".py" else ["bash"]
    code = subprocess.run([*command, str(script)], cwd=workdir).returncode
    sys.exit(code if code >= 0 else 128 - code)  # a negative code is a signal


if __name__ == "__main__":
    main()
