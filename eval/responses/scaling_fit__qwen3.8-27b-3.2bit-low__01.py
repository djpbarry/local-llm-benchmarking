import math
import numpy as np
import pandas as pd


def _parse_float(s):
    """Parse a string to a finite float, returning None on failure."""
    if s is None:
        return None
    s = str(s).strip()
    if s == '':
        return None
    try:
        v = float(s)
    except (ValueError, OverflowError):
        return None
    if not math.isfinite(v):
        return None
    return v


def summarise(csv_path):
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

    # Ensure all expected columns are present
    for col in ['crop', 'model', 'task', 'status', 'error', 'voxels', 'bytes', 'median_s']:
        if col not in df.columns:
            df[col] = ''

    # Strip whitespace
    for col in df.columns:
        df[col] = df[col].str.strip()

    if df.empty:
        return []

    # Deduplicate: for each (crop, model, task), keep only the last row in file order
    deduped = df.groupby(['crop', 'model', 'task'], as_index=False).last()

    # Collect runs per (model, task)
    runs_by_mt = {}
    for _, row in deduped.iterrows():
        key = (row['model'], row['task'])
        if key not in runs_by_mt:
            runs_by_mt[key] = []

        is_failed = (row['status'] != 'done') or (row['error'] != '')
        voxels = _parse_float(row['voxels'])
        median_s = _parse_float(row['median_s'])
        bytes_ = _parse_float(row['bytes'])

        runs_by_mt[key].append({
            'is_failed': is_failed,
            'voxels': voxels,
            'median_s': median_s,
            'bytes': bytes_,
        })

    results = []
    for (model, task) in sorted(runs_by_mt.keys()):
        runs = runs_by_mt[(model, task)]

        used = []          # runs used for the fit
        failed_voxels = [] # voxels of failed runs (finite only)
        n_excluded = 0

        for r in runs:
            if r['is_failed']:
                n_excluded += 1
                if r['voxels'] is not None:
                    failed_voxels.append(r['voxels'])
            else:
                if r['voxels'] is not None and r['median_s'] is not None:
                    used.append(r)
                else:
                    n_excluded += 1

        n_used = len(used)

        # Ordinary least squares: median_s = a + b * voxels
        fixed_s = None
        s_per_voxel = None
        gpu_hours_per_tb = None

        if n_used >= 2:
            x_vals = [r['voxels'] for r in used]
            y_vals = [r['median_s'] for r in used]
            if len(set(x_vals)) >= 2:
                x = np.array(x_vals, dtype=float)
                y = np.array(y_vals, dtype=float)
                x_mean = x.mean()
                y_mean = y.mean()
                ss_xy = np.sum((x - x_mean) * (y - y_mean))
                ss_xx = np.sum((x - x_mean) ** 2)
                b = ss_xy / ss_xx
                a = y_mean - b * x_mean
                s_per_voxel = float(b)
                fixed_s = float(a)

        if s_per_voxel is not None:
            ratios = []
            for r in used:
                if r['bytes'] is not None and r['voxels'] is not None and r['voxels'] != 0:
                    ratios.append(r['bytes'] / r['voxels'])
            if ratios:
                m = float(np.median(ratios))
                if m != 0:
                    gpu_hours_per_tb = s_per_voxel * 1e12 / (m * 3600)

        largest_ok_voxels = max(r['voxels'] for r in used) if used else None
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
