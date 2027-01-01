import csv
import math
from collections import defaultdict

import numpy as np


def _try_float(s):
    """Parse a string as a finite float; return None if it fails."""
    if s is None:
        return None
    s = s.strip()
    if s == '':
        return None
    try:
        val = float(s)
    except (ValueError, TypeError):
        return None
    if not math.isfinite(val):
        return None
    return val


def summarise(csv_path):
    with open(csv_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # Deduplicate: keep only the last row for each (crop, model, task)
    last_by_key = {}
    for row in rows:
        key = (row['crop'], row['model'], row['task'])
        last_by_key[key] = row

    # Group surviving runs by (model, task)
    groups = defaultdict(list)
    for row in last_by_key.values():
        groups[(row['model'], row['task'])].append(row)

    results = []
    for (model, task) in sorted(groups.keys()):
        runs = groups[(model, task)]

        used_runs = []
        failed_runs = []

        for row in runs:
            status = (row['status'] or '').strip()
            error = (row['error'] or '').strip()
            is_failed = (status != 'done') or (error != '')

            if is_failed:
                failed_runs.append(row)
            else:
                vox = _try_float(row['voxels'])
                med = _try_float(row['median_s'])
                if vox is not None and med is not None:
                    used_runs.append(row)

        n_used = len(used_runs)
        n_excluded = len(runs) - n_used

        # OLS fit: median_s = a + b * voxels
        fixed_s = None
        s_per_voxel = None
        gpu_hours_per_tb = None

        if n_used >= 2:
            x = np.array([_try_float(r['voxels']) for r in used_runs], dtype=float)
            y = np.array([_try_float(r['median_s']) for r in used_runs], dtype=float)

            if len(set(x)) >= 2:
                n = len(x)
                sum_xy = np.sum(x * y)
                sum_x = np.sum(x)
                sum_y = np.sum(y)
                sum_x2 = np.sum(x * x)
                denom = n * sum_x2 - sum_x * sum_x

                if denom != 0:
                    b = (n * sum_xy - sum_x * sum_y) / denom
                    a = (sum_y - b * sum_x) / n
                    fixed_s = float(a)
                    s_per_voxel = float(b)

                    # gpu_hours_per_tb
                    ratios = []
                    for r in used_runs:
                        vox = _try_float(r['voxels'])
                        byt = _try_float(r['bytes'])
                        if byt is not None and vox is not None and vox != 0:
                            ratios.append(byt / vox)

                    if ratios:
                        bytes_per_voxel = float(np.median(ratios))
                        if bytes_per_voxel != 0:
                            gpu_hours_per_tb = b * 1e12 / bytes_per_voxel / 3600

        # largest_ok_voxels
        if used_runs:
            largest_ok_voxels = max(_try_float(r['voxels']) for r in used_runs)
        else:
            largest_ok_voxels = None

        # smallest_failed_voxels
        failed_voxels = [
            _try_float(r['voxels'])
            for r in failed_runs
            if _try_float(r['voxels']) is not None
        ]
        smallest_failed_voxels = min(failed_voxels) if failed_voxels else None

        results.append({
            'model': model,
            'task': task,
            'n_used': n_used,
            'n_excluded': n_excluded,
            'fixed_s': fixed_s,
            's_per_voxel': s_per_voxel,
            'gpu_hours_per_tb': gpu_hours_per_tb,
            'largest_ok_voxels': largest_ok_voxels,
            'smallest_failed_voxels': smallest_failed_voxels,
        })

    return results
