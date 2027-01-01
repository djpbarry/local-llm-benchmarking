import numpy as np
import pandas as pd


def summarise(csv_path):
    df = pd.read_csv(csv_path)

    # Track original row order for deduplication
    df["_row"] = np.arange(len(df))

    # Deduplicate: keep only the last occurrence for each (crop, model, task)
    df = (
        df.sort_values("_row")
        .drop_duplicates(subset=["crop", "model", "task"], keep="last")
        .reset_index(drop=True)
    )

    # Parse numeric fields safely
    def _parse_numeric(val):
        if pd.isna(val):
            return np.nan
        try:
            v = float(val)
            return v if np.isfinite(v) else np.nan
        except (ValueError, TypeError):
            return np.nan

    df["voxels_num"] = df["voxels"].apply(_parse_numeric)
    df["bytes_num"] = df["bytes"].apply(_parse_numeric)
    df["median_s_num"] = df["median_s"].apply(_parse_numeric)

    # Determine failure: status != 'done' OR error is not blank
    def _is_failed(row):
        status = row["status"]
        status = str(status).strip() if pd.notna(status) else ""
        error = row["error"]
        error = str(error).strip() if pd.notna(error) else ""
        return status != "done" or error != ""

    df["failed"] = df.apply(_is_failed, axis=1)

    # A run is "used" for the fit if it didn't fail and voxels & median_s are finite
    df["used"] = (
        (~df["failed"])
        & df["voxels_num"].notna()
        & df["median_s_num"].notna()
    )

    results = []

    for (model, task), group in df.groupby(["model", "task"]):
        used = group[group["used"]]
        failed = group[group["failed"]]

        n_used = len(used)
        n_excluded = len(group) - n_used

        # OLS fit: median_s = a + b * voxels
        fixed_s = None
        s_per_voxel = None

        if n_used >= 2:
            x = used["voxels_num"].values.astype(float)
            y = used["median_s_num"].values.astype(float)
            if len(np.unique(x)) >= 2:
                X = np.column_stack([np.ones(len(x)), x])
                coeffs, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
                fixed_s = float(coeffs[0])
                s_per_voxel = float(coeffs[1])

        # Largest voxels among used runs
        largest_ok_voxels = float(used["voxels_num"].max()) if n_used > 0 else None

        # Smallest voxels among failed runs (finite only)
        failed_voxels = failed["voxels_num"].dropna()
        smallest_failed_voxels = (
            float(failed_voxels.min()) if len(failed_voxels) > 0 else None
        )

        # gpu_hours_per_tb
        gpu_hours_per_tb = None
        if s_per_voxel is not None:
            valid = used[used["bytes_num"].notna()]
            if len(valid) > 0:
                ratios = valid["bytes_num"].values / valid["voxels_num"].values
                bytes_per_voxel = float(np.median(ratios))
                if bytes_per_voxel != 0 and np.isfinite(bytes_per_voxel):
                    voxels_per_tb = 1e12 / bytes_per_voxel
                    gpu_hours_per_tb = float(s_per_voxel * voxels_per_tb / 3600.0)

        results.append(
            {
                "model": model,
                "task": task,
                "n_used": n_used,
                "n_excluded": n_excluded,
                "fixed_s": fixed_s,
                "s_per_voxel": s_per_voxel,
                "gpu_hours_per_tb": gpu_hours_per_tb,
                "largest_ok_voxels": largest_ok_voxels,
                "smallest_failed_voxels": smallest_failed_voxels,
            }
        )

    results.sort(key=lambda d: (d["model"], d["task"]))
    return results
