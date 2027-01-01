import math
import tempfile
from pathlib import Path

HEADER = "crop,model,task,status,error,voxels,bytes,median_s"
KEYS = [
    "model", "task", "n_used", "n_excluded", "fixed_s", "s_per_voxel", "gpu_hours_per_tb",
    "largest_ok_voxels", "smallest_failed_voxels",
]
# 2 s plus 1 s per million voxels, at 4 bytes per voxel: 1e12 / 4 * 1e-6 / 3600 hours per TB
GOOD = ["c1,cp,nuclei,done,,1000000,4000000,3", "c2,cp,nuclei,done,,3000000,12000000,5",
        "c3,cp,nuclei,done,,8000000,32000000,10"]
GOOD_WANT = ("cp", "nuclei", 3, 0, 2, 1e-6, 1e6 / 4 / 3600, 8e6, None)


def same(solution, rows, *wanted):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "results.csv"
        path.write_text("\n".join([HEADER, *rows]) + "\n")
        got = solution.summarise(path)
    names = [(g["model"], g["task"]) for g in got]
    assert names == [w[:2] for w in wanted], f"methods {names}, not {[w[:2] for w in wanted]}"
    for result, want in zip(got, wanted):
        for key, value in zip(KEYS[2:], want[2:], strict=True):
            have = result[key]
            if value is None or have is None:
                good = have is value
            else:
                good = math.isclose(have, value, rel_tol=1e-6, abs_tol=1e-12)
            assert good, f"{want[:2]} {key} is {have!r}, not {value!r}"


def check_simple_fit(solution):
    same(solution, GOOD, GOOD_WANT)


def check_noisy_fit(solution):
    rows = [f"c{i},cp,nuclei,done,,{v},{2 * v},{t}" for i, (v, t) in enumerate([(1, 1), (2, 3), (3, 2), (4, 6)])]
    same(solution, rows, ("cp", "nuclei", 4, 0, -0.5, 1.4, 1.4 * 1e12 / 2 / 3600, 4, None))


def check_failed_runs(solution):
    rows = GOOD + ["c4,cp,nuclei,failed,out of memory,64000000,256000000,",
                   "c5,cp,nuclei,skipped,,32000000,128000000,",
                   "c6,cp,nuclei,killed,,,,"]
    same(solution, rows, ("cp", "nuclei", 3, 3, *GOOD_WANT[4:8], 32e6))


def check_done_with_error_is_failed(solution):
    rows = GOOD + ["c4,cp,nuclei,done,no cells found,500000,2000000,90"]
    same(solution, rows, ("cp", "nuclei", 3, 1, *GOOD_WANT[4:8], 5e5))


def check_missing_times_are_not_failures(solution):
    rows = GOOD + ["c4,cp,nuclei,done,,16000000,64000000,", "c5,cp,nuclei,done,,16000000,64000000,nan",
                   "c6,cp,nuclei,done,,16000000,64000000,inf", "c7,cp,nuclei,done,,,64000000,4",
                   "c8,cp,nuclei,done,,16000000,64000000,n/a"]
    same(solution, rows, ("cp", "nuclei", 3, 5, *GOOD_WANT[4:]))


def check_rerun_replaces_failure(solution):
    rows = ["c3,cp,nuclei,failed,timeout,8000000,32000000,"] + GOOD
    same(solution, rows, GOOD_WANT)


def check_rerun_that_failed_replaces_success(solution):
    rows = GOOD + ["c3,cp,nuclei,failed,timeout,8000000,32000000,"]
    same(solution, rows, ("cp", "nuclei", 2, 1, 2, 1e-6, 1e6 / 4 / 3600, 3e6, 8e6))


def check_bytes_per_voxel_is_a_median(solution):
    rows = ["c1,cp,nuclei,done,,1000000,2000000,3", "c2,cp,nuclei,done,,3000000,,5",
            "c3,cp,nuclei,done,,8000000,16000000,10", "c4,cp,nuclei,done,,10000000,90000000,12"]
    same(solution, rows, ("cp", "nuclei", 4, 0, 2, 1e-6, 1e6 / 2 / 3600, 1e7, None))


def check_no_bytes(solution):
    rows = ["c1,cp,nuclei,done,,1000000,,3", "c2,cp,nuclei,done,,3000000,,5"]
    same(solution, rows, ("cp", "nuclei", 2, 0, 2, 1e-6, None, 3e6, None))


def check_one_size_has_no_fit(solution):
    rows = ["c1,cp,nuclei,done,,1000000,4000000,3", "c2,cp,nuclei,done,,1000000,4000000,4"]
    same(solution, rows, ("cp", "nuclei", 2, 0, None, None, None, 1e6, None))


def check_several_methods(solution):
    rows = ["c1,zz,cells,failed,out of memory,5000000,20000000,"] + GOOD[::-1]
    rows += [row.replace("nuclei", "cells") for row in GOOD[:2]]
    same(
        solution, rows, ("cp", "cells", 2, 0, 2, 1e-6, 1e6 / 4 / 3600, 3e6, None), GOOD_WANT,
        ("zz", "cells", 0, 1, None, None, None, None, 5e6),
    )


def check_large_sizes(solution):
    rows = [f"c{i},cp,nuclei,done,,{v},{4 * v},{20 + v * 1e-9}" for i, v in enumerate([10**9, 10**10, 10**11])]
    same(solution, rows, ("cp", "nuclei", 3, 0, 20, 1e-9, 1e3 / 4 / 3600, 1e11, None))
