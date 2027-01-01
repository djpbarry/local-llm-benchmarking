# Adapted from gpu-benchmark/fit_scaling.py
import csv
import math
from collections import defaultdict

import numpy as np


def fnum(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def summarise(csv_path):
    latest = {}
    with open(csv_path, newline="") as f:
        for r in csv.DictReader(f):
            latest[r["crop"], r["model"], r["task"]] = r  # a rerun replaces the earlier row
    methods = defaultdict(list)
    for r in latest.values():
        methods[r["model"], r["task"]].append(r)

    out = []
    for (model, task), rows in sorted(methods.items()):
        failed = [r for r in rows if r["status"] != "done" or r["error"]]
        valid = [
            r for r in rows
            if r not in failed and fnum(r["median_s"]) is not None and fnum(r["voxels"]) is not None
        ]
        v = np.array([fnum(r["voxels"]) for r in valid])
        t = np.array([fnum(r["median_s"]) for r in valid])
        bytes_per_voxel = [fnum(r["bytes"]) / fnum(r["voxels"]) for r in valid if fnum(r["bytes"])]
        failed_sizes = [x for x in (fnum(r["voxels"]) for r in failed) if x is not None]
        a = b = per_tb = None
        if len(set(v)) >= 2:
            b, a = (float(x) for x in np.polyfit(v, t, 1))
            if bytes_per_voxel:
                per_tb = b * (1e12 / float(np.median(bytes_per_voxel))) / 3600
        out.append({
            "model": model, "task": task, "n_used": len(valid), "n_excluded": len(rows) - len(valid),
            "fixed_s": a, "s_per_voxel": b, "gpu_hours_per_tb": per_tb,
            "largest_ok_voxels": float(v.max()) if len(v) else None,
            "smallest_failed_voxels": min(failed_sizes, default=None),
        })
    return out
