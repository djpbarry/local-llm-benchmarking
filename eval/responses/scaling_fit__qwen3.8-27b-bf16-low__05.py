"""Summarise how running time of image segmentation methods grows with image size."""

import math
import numpy as np
import pandas as pd


def summarise(csv_path):
    """Read a CSV of segmentation runs and return a list of summary dicts.

    Each dict corresponds to a (model, task) pair and contains fit parameters
    and diagnostic counts.
    """
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

    # Ensure all expected columns exist (defensive)
    for col in ('crop', 'model', 'task', 'status', 'error', 'voxels', 'bytes', 'median_s'):
        if col not in df.columns:
            df[col] = ''

    # --- Deduplicate: keep only the last row for each (crop, model, task) ---
    df = df.drop_duplicates(subset=['crop', 'model', 'task'], keep='last').reset_index(drop=True)

    # --- Helpers ---
    def _to_float(val):
        """Return a finite float, or None if the value is blank/non-numeric/non-finite."""
        if not isinstance(val, str):
            val = str(val)
        val = val.strip()
        if val == '':
            return None
        try:
            f = float(val)
        except (ValueError, OverflowError):
            return None
        if not math.isfinite(f):
            return None
        return f

    # --- Determine which (model, task) combos exist ---
    combos = sorted(set(zip(df['model'].str.strip(), df['task'].str.strip())))

    results = []

    for model, task in combos:
        mask = (df['model'].str.strip() == model) & (df['task'].str.strip() == task)
        subset = df[mask]
        total = len(subset)

        used_runs = []    # not failed + finite voxels & median_s
        failed_runs = []  # failed (status != done or error non-blank)

        for _, row in subset.iterrows():
            status = row['status'].strip()
            error = row['error'].strip()
            voxels = _to_float(row['voxels'])
            median_s = _to_float(row['median_s'])
            byte_val = _to_float(row['bytes'])

            is_failed = (status != 'done') or (error != '')

            if is_failed:
                failed_runs.append({'voxels': voxels, 'bytes': byte_val, 'median_s': median_s})
            else:
                if voxels is not None and median_s is not None:
                    used_runs.append({'voxels': voxels, 'bytes': byte_val, 'median_s': median_s})

        n_used = len(used_runs)
        n_excluded = total - n_used

        # --- OLS fit: median_s = a + b * voxels ---
        fixed_s = None
        s_per_voxel = None
        gpu_hours_per_tb = None
        largest_ok_voxels = None

        if n_used >= 2:
            x = np.array([r['voxels'] for r in used_runs], dtype=float)
            y = np.array([r['median_s'] for r in used_runs], dtype=float)

            # Need at least two *different* image sizes
            if len(np.unique(x)) >= 2:
                slope, intercept = np.polyfit(x, y, 1)
                s_per_voxel = float(slope)
                fixed_s = float(intercept)

                # gpu_hours_per_tb from b
                # bytes_per_voxel = median(bytes / voxels) over used runs with finite bytes
                ratios = []
                for r in used_runs:
                    if r['bytes'] is not None and r['voxels'] != 0:
                        ratios.append(r['bytes'] / r['voxels'])

                if ratios:
                    bytes_per_voxel = float(np.median(ratios))
                    if bytes_per_voxel > 0:
                        # seconds per TB = b * (10^12 / bytes_per_voxel)
                        # hours per TB  = seconds / 3600
                        gpu_hours_per_tb = s_per_voxel * (1e12 / bytes_per_voxel) / 3600.0

        if n_used > 0:
            largest_ok_voxels = max(r['voxels'] for r in used_runs)

        # --- smallest_failed_voxels ---
        failed_voxels = [r['voxels'] for r in failed_runs if r['voxels'] is not None]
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
