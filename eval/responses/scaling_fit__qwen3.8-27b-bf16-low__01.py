import numpy as np
import pandas as pd


def summarise(csv_path):
    df = pd.read_csv(csv_path)

    # Ensure all expected columns exist
    for col in ['crop', 'model', 'task', 'status', 'error', 'voxels', 'bytes', 'median_s']:
        if col not in df.columns:
            df[col] = ''

    # Step 1: Deduplicate – keep only the last row for each (crop, model, task)
    df = df.drop_duplicates(subset=['crop', 'model', 'task'], keep='last').reset_index(drop=True)

    # Helper: parse a value as a finite float, return None otherwise
    def parse_finite(x):
        if pd.isna(x):
            return None
        if isinstance(x, str):
            x = x.strip()
            if x == '':
                return None
        try:
            val = float(x)
        except (ValueError, TypeError):
            return None
        if not np.isfinite(val):
            return None
        return val

    # Helper: check if a value is blank (NaN or empty string)
    def is_blank(x):
        if pd.isna(x):
            return True
        return str(x).strip() == ''

    # Step 2: Determine failure and parse numeric columns
    df['failed'] = (
        (df['status'].apply(lambda s: pd.isna(s) or str(s) != 'done'))
        | (df['error'].apply(lambda e: not is_blank(e)))
    )
    df['voxels_f'] = df['voxels'].apply(parse_finite)
    df['bytes_f'] = df['bytes'].apply(parse_finite)
    df['median_s_f'] = df['median_s'].apply(parse_finite)

    # A run is used for the fit if it did not fail and has finite voxels and median_s
    df['used'] = (~df['failed']) & df['voxels_f'].notna() & df['median_s_f'].notna()

    # Step 3: Build results per (model, task)
    results = []

    for (model, task), group in df.groupby(['model', 'task'], sort=True):
        used = group[group['used']]
        failed = group[group['failed']]

        n_used = len(used)
        n_excluded = len(group) - n_used

        # OLS fit: median_s = a + b * voxels
        fixed_s = None
        s_per_voxel = None
        if n_used >= 2:
            x = used['voxels_f'].values
            y = used['median_s_f'].values
            if len(np.unique(x)) >= 2:
                coeffs = np.polyfit(x, y, 1)  # returns [slope, intercept]
                s_per_voxel = float(coeffs[0])
                fixed_s = float(coeffs[1])

        # largest_ok_voxels
        if n_used > 0:
            largest_ok_voxels = float(used['voxels_f'].max())
        else:
            largest_ok_voxels = None

        # smallest_failed_voxels
        failed_voxels = failed['voxels_f'].dropna()
        if len(failed_voxels) > 0:
            smallest_failed_voxels = float(failed_voxels.min())
        else:
            smallest_failed_voxels = None

        # gpu_hours_per_tb
        gpu_hours_per_tb = None
        if s_per_voxel is not None and n_used > 0:
            # bytes per voxel: median of (bytes / voxels) over used runs with finite bytes
            valid = used[used['bytes_f'].notna() & (used['voxels_f'] != 0)]
            if len(valid) > 0:
                ratios = (valid['bytes_f'] / valid['voxels_f']).values
                bytes_per_voxel = float(np.median(ratios))
                if np.isfinite(bytes_per_voxel) and bytes_per_voxel != 0:
                    gpu_hours_per_tb = s_per_voxel * 1e12 / (bytes_per_voxel * 3600.0)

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

    results.sort(key=lambda r: (r['model'], r['task']))
    return results
