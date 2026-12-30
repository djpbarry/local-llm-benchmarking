"""Run ONE response on ONE image, as a notebook cell would. Started by runner.py.

Usage: python harness.py <workdir> <image name> <channels_last|channels_first>

<workdir> holds response.py and a copy of the image. Figures and output.json
are written to <workdir>/_out.
"""

import json
import os
import resource
import sys
import traceback
from pathlib import Path


GIB = 1024**3


def main():
    resource.setrlimit(resource.RLIMIT_AS, (16 * GIB, 16 * GIB))  # memory
    resource.setrlimit(resource.RLIMIT_FSIZE, (GIB, GIB))  # size of any one file

    workdir, image_name, order = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
    os.chdir(workdir)
    out_dir = workdir / "_out"
    out_dir.mkdir()

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output
    from skimage import io
    from traitlets.config import Config

    img = io.imread(image_name)
    if img.shape != (501, 667, 4):
        raise RuntimeError(f"unexpected image shape {img.shape}")
    if order == "channels_first":
        img = np.ascontiguousarray(np.moveaxis(img, -1, 0))

    n_figures = 0

    def save_figures(*args, **kwargs):
        nonlocal n_figures
        for number in plt.get_fignums():
            n_figures += 1
            plt.figure(number).savefig(out_dir / f"figure_{n_figures}.png", dpi=100)
        plt.close("all")

    plt.show = save_figures

    tracebacks = []

    class Shell(InteractiveShell):
        # Keep the traceback as a notebook would show it, for retry.py
        def _showtraceback(self, etype, evalue, stb):
            tracebacks.append(self.InteractiveTB.stb2text(stb))
            super()._showtraceback(etype, evalue, stb)

        # Let "%matplotlib inline" run without changing the backend
        def enable_gui(self, gui=None):
            pass

        def enable_matplotlib(self, gui=None):
            return gui, "agg"

    config = Config()
    config.HistoryManager.enabled = False
    config.InteractiveShell.colors = "nocolor"
    shell = Shell.instance(config=config)
    shell.push({"img": img, "filename": image_name})

    code = (workdir / "response.py").read_text(encoding="utf-8")
    figure_error = None
    # Entering display_trap first stops run_cell replacing the capturing display
    # hook, so a table on the last line of the cell is captured in full
    with shell.display_trap, capture_output() as captured:
        result = shell.run_cell(code)
        try:
            save_figures()  # figures left open without plt.show()
        except Exception:
            figure_error = traceback.format_exc()

    error = result.error_before_exec or result.error_in_exec
    displays = [
        {k: v for k, v in output.data.items() if k.startswith("text/") and isinstance(v, str)}
        for output in captured.outputs
    ]
    (out_dir / "output.json").write_text(
        json.dumps(
            {
                "error": f"{type(error).__name__}: {error}" if error else None,
                "traceback": tracebacks[-1] if error and tracebacks else None,
                "figure_error": figure_error,
                "stdout": captured.stdout,
                "stderr": captured.stderr,
                "displays": displays,
                "n_figures": n_figures,
            }
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
