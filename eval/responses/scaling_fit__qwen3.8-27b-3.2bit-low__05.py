import pandas as pd
import numpy as np


def summarise(csv_path):
    df = pd.read_csv(csv_path)

    # Deduplicate: keep the last row for each (crop, model, task)
    df = df.drop_duplicates(subset=['crop', 'model', 'task'], keep='last').reset_index(drop=True)

    # Helper: check if a value is blank (NaN or empty/whitespace string)
    def _is_blank(val):
        if pd.isna(val):
            return True
        if isinstance(val, str) and val.strip() == '':
            return True
        return False

    # Helper: convert to finite float or NaN
    def _to_finite_float(val):
        if pd.isna(val):
            return np.nan
        try:
            f = float(val)
        except (ValueError, TypeError):
            return np.nan
        if not np.isfinite(f):
            return np.nan
        return f

    # Mark failed runs: status != 'done' or error is not blank
    def _is_failed(row):
        if row['status'] != 'done':
            return True
        if not _is_blank(row['error']):
            return True
        return False

    df['_failed'] = df.apply(_is_failed, axis=1)
    df['_voxels'] = df['voxels'].apply(_to_finite_float)
    df['_median_s'] = df['median_s'].apply(_to_finite_float)
    df['_bytes'] = df['bytes'].apply(_to_finite_float)

    # Used for fit: not failed, voxels and median_s are finite
    df['_used'] = (~df['_failed']) & df['_voxels'].notna() & df['_median_s'].notna()

    results = []
    for (model, task), group in df.groupby(['model', 'task'], sort=True):
        n_used = int(group['_used'].sum())
        n_excluded = int(len(group) - n_used)

        used = group[group['_used']]

        fixed_s = None
        s_per_voxel = None
        gpu_hours_per_tb = None

        # OLS fit requires at least two distinct voxel values
        if n_used >= 2 and used['_voxels'].nunique() >= 2:
            x = used['_voxels'].values.astype(float)
            y = used['_median_s'].values.astype(float)
            b, a = np.polyfit(x, y, 1)
            fixed_s = float(a)
            s_per_voxel = float(b)

            # gpu_hours_per_tb: median of bytes/voxels over used runs with finite bytes
            valid = used[used['_bytes'].notna()]
            if len(valid) > 0:
                bpv = valid['_bytes'] / valid['_voxels']
                median_bpv = float(np.median(bpv))
                if np.isfinite(median_bpv) and median_bpv != 0:
                    gpu_hours_per_tb = (s_per_voxel / median_bpv) * (10 ** 12) / 3600.0

        largest_ok_voxels = float(used['_voxels'].max()) if n_used > 0 else None

        failed = group[group['_failed']]
        failed_vox = failed['_voxels'].dropna()
        smallest_failed_voxels = float(failed_vox.min()) if len(failed_vox) > 0 else None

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

    results.sort(key=lambda d: (d['model'], d['task']))
    return results
