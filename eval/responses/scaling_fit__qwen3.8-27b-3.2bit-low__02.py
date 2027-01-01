import numpy as np
import pandas as pd


def summarise(csv_path):
    df = pd.read_csv(csv_path)

    # Ensure string columns are properly handled
    for col in ['crop', 'model', 'task', 'status', 'error']:
        df[col] = df[col].fillna('').astype(str)

    # Deduplicate: keep only the last row for each (crop, model, task)
    df = df.drop_duplicates(subset=['crop', 'model', 'task'], keep='last').reset_index(drop=True)

    # Helper: convert to finite float or NaN
    def to_finite(x):
        if pd.isna(x):
            return np.nan
        if isinstance(x, str) and x.strip() == '':
            return np.nan
        try:
            v = float(x)
            return v if np.isfinite(v) else np.nan
        except (ValueError, TypeError):
            return np.nan

    df['voxels_f'] = df['voxels'].apply(to_finite)
    df['bytes_f'] = df['bytes'].apply(to_finite)
    df['median_s_f'] = df['median_s'].apply(to_finite)

    # A run failed if status is not 'done' or error is not blank
    df['failed'] = (df['status'].str.strip() != 'done') | (df['error'].str.strip() != '')

    # A run is used for the fit if it did not fail and both voxels and median_s are finite
    df['used'] = (~df['failed']) & df['voxels_f'].notna() & df['median_s_f'].notna()

    # Group by (model, task); groupby(sort=True) sorts by model then task
    results = []
    for (model, task), group in df.groupby(['model', 'task']):
        n_used = int(group['used'].sum())
        n_excluded = len(group) - n_used

        used_group = group[group['used']]

        # OLS fit: median_s = a + b * voxels
        fixed_s = None
        s_per_voxel = None

        if n_used >= 2 and used_group['voxels_f'].nunique() >= 2:
            x = used_group['voxels_f'].values.astype(float)
            y = used_group['median_s_f'].values.astype(float)
            coeffs = np.polyfit(x, y, 1)
            s_per_voxel = float(coeffs[0])
            fixed_s = float(coeffs[1])

        # gpu_hours_per_tb: b * median(bytes/voxels) * 1e12 / 3600
        gpu_hours_per_tb = None
        if s_per_voxel is not None:
            valid = used_group['bytes_f'].notna() & (used_group['voxels_f'] != 0)
            ratios = used_group.loc[valid, 'bytes_f'] / used_group.loc[valid, 'voxels_f']
            if len(ratios) > 0:
                med_ratio = float(np.median(ratios))
                gpu_hours_per_tb = s_per_voxel * med_ratio * 1e12 / 3600.0

        # largest_ok_voxels
        if n_used > 0:
            largest_ok_voxels = float(used_group['voxels_f'].max())
        else:
            largest_ok_voxels = None

        # smallest_failed_voxels
        failed_group = group[group['failed']]
        failed_voxels = failed_group['voxels_f'].dropna()
        if len(failed_voxels) > 0:
            smallest_failed_voxels = float(failed_voxels.min())
        else:
            smallest_failed_voxels = None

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
