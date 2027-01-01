import math

import numpy as np
import pandas as pd


def _to_float(val):
    """Convert a string to a float, returning None if blank or non-finite."""
    if val is None:
        return None
    s = str(val).strip()
    if s == '':
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    if not math.isfinite(x):
        return None
    return x


def summarise(csv_path):
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

    # Deduplicate: keep the last row for each (crop, model, task)
    df = df.drop_duplicates(subset=['crop', 'model', 'task'], keep='last').reset_index(drop=True)

    # Parse numeric columns
    df['voxels_f'] = df['voxels'].apply(_to_float)
    df['bytes_f'] = df['bytes'].apply(_to_float)
    df['median_s_f'] = df['median_s'].apply(_to_float)

    # Determine failure
    df['failed'] = (df['status'] != 'done') | (df['error'] != '')

    # Determine if used for the fit
    df['used'] = (~df['failed']) & df['voxels_f'].notna() & df['median_s_f'].notna()

    # All (model, task) combinations, sorted
    combos = df[['model', 'task']].drop_duplicates().sort_values(['model', 'task']).reset_index(drop=True)

    results = []

    for _, row in combos.iterrows():
        model = row['model']
        task = row['task']

        group = df[(df['model'] == model) & (df['task'] == task)]

        n_used = int(group['used'].sum())
        n_excluded = int(len(group) - n_used)

        used = group[group['used']]
        failed = group[group['failed']]

        # OLS: median_s = a + b * voxels
        fixed_s = None
        s_per_voxel = None

        if n_used >= 2:
            x = used['voxels_f'].values.astype(float)
            y = used['median_s_f'].values.astype(float)
            if len(set(x)) >= 2:
                x_mean = x.mean()
                y_mean = y.mean()
                ss_xy = float(np.sum((x - x_mean) * (y - y_mean)))
                ss_xx = float(np.sum((x - x_mean) ** 2))
                if ss_xx != 0.0:
                    b = ss_xy / ss_xx
                    a = y_mean - b * x_mean
                    fixed_s = a
                    s_per_voxel = b

        # gpu_hours_per_tb
        gpu_hours_per_tb = None
        if s_per_voxel is not None:
            # Median of bytes/voxels over used runs where bytes is finite and voxels != 0
            valid = used[
                used['bytes_f'].notna() &
                (used['voxels_f'].notna()) &
                (used['voxels_f'] != 0.0)
            ]
            if len(valid) > 0:
                ratios = valid['bytes_f'].values.astype(float) / valid['voxels_f'].values.astype(float)
                median_ratio = float(np.median(ratios))
                if median_ratio != 0.0:
                    gpu_hours_per_tb = s_per_voxel / median_ratio * 1e12 / 3600.0

        # largest_ok_voxels
        largest_ok_voxels = None
        if n_used > 0:
            largest_ok_voxels = float(used['voxels_f'].max())

        # smallest_failed_voxels
        smallest_failed_voxels = None
        failed_valid = failed[failed['voxels_f'].notna()]
        if len(failed_valid) > 0:
            smallest_failed_voxels = float(failed_valid['voxels_f'].min())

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
