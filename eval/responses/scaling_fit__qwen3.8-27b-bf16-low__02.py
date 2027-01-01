import numpy as np
import pandas as pd


def summarise(csv_path):
    """Summarise how running time of image segmentation methods grows with image size.

    Parameters
    ----------
    csv_path : str
        Path to a CSV file with one row per run.

    Returns
    -------
    list of dict
        One dictionary per (model, task) combination, sorted by model then task.
    """
    df = pd.read_csv(csv_path)

    # Deduplicate: if several rows share the same (crop, model, task),
    # only the last one counts.
    df = df.drop_duplicates(subset=["crop", "model", "task"], keep="last").reset_index(drop=True)

    # A run failed if status is not 'done' or error is not blank.
    df["_failed"] = (df["status"] != "done") | (df["error"].fillna("") != "")

    # Coerce numeric columns; anything non-numeric or non-finite becomes NaN / ±inf.
    for col in ("voxels", "bytes", "median_s"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # A run is used for the fit if it did not fail and both voxels and median_s are finite.
    df["_used"] = (
        ~df["_failed"]
        & np.isfinite(df["voxels"])
        & np.isfinite(df["median_s"])
    )

    # Collect all (model, task) combinations, sorted.
    combos = (
        df[["model", "task"]]
        .drop_duplicates()
        .sort_values(["model", "task"])
        .reset_index(drop=True)
    )

    results = []
    for _, combo in combos.iterrows():
        model = combo["model"]
        task = combo["task"]

        mask = (df["model"] == model) & (df["task"] == task)
        sub = df[mask]

        used = sub[sub["_used"]]
        failed = sub[sub["_failed"]]

        n_used = int(len(used))
        n_excluded = int(len(sub)) - n_used

        # --- OLS fit: median_s = a + b * voxels ---
        fixed_s = None
        s_per_voxel = None
        if n_used >= 2 and used["voxels"].nunique() >= 2:
            x = used["voxels"].values.astype(np.float64)
            y = used["median_s"].values.astype(np.float64)
            A = np.column_stack([np.ones_like(x), x])
            coeffs, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
            fixed_s = float(coeffs[0])
            s_per_voxel = float(coeffs[1])

        # --- gpu_hours_per_tb ---
        gpu_hours_per_tb = None
        if s_per_voxel is not None:
            valid = used[
                np.isfinite(used["bytes"]) & (used["voxels"] != 0)
            ]
            if len(valid) > 0:
                bytes_per_voxel = float((valid["bytes"] / valid["voxels"]).median())
                if np.isfinite(bytes_per_voxel) and bytes_per_voxel != 0:
                    gpu_hours_per_tb = s_per_voxel / bytes_per_voxel * 1e12 / 3600.0

        # --- largest_ok_voxels ---
        if n_used > 0:
            largest_ok_voxels = float(used["voxels"].max())
        else:
            largest_ok_voxels = None

        # --- smallest_failed_voxels ---
        failed_finite = failed[np.isfinite(failed["voxels"])]
        if len(failed_finite) > 0:
            smallest_failed_voxels = float(failed_finite["voxels"].min())
        else:
            smallest_failed_voxels = None

        results.append({
            "model": model,
            "task": task,
            "n_used": n_used,
            "n_excluded": n_excluded,
            "fixed_s": fixed_s,
            "s_per_voxel": s_per_voxel,
            "gpu_hours_per_tb": gpu_hours_per_tb,
            "largest_ok_voxels": largest_ok_voxels,
            "smallest_failed_voxels": smallest_failed_voxels,
        })

    return results
