import math

import numpy as np
import pandas as pd


def summarise(csv_path):
    df = pd.read_csv(csv_path)

    # Step 1: Deduplicate – keep only the last row per (crop, model, task)
    df = df.drop_duplicates(subset=["crop", "model", "task"], keep="last").reset_index(drop=True)

    # Step 2: Coerce numeric columns
    for col in ("voxels", "bytes", "median_s"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Helper: is the value a finite number (not NaN, not inf)?
    def _finite(s):
        return s.notna() & np.isfinite(s)

    df["finite_voxels"] = _finite(df["voxels"])
    df["finite_bytes"] = _finite(df["bytes"])
    df["finite_median"] = _finite(df["median_s"])

    # Step 3: Determine failure
    # A run failed if status is not "done" OR error is not blank.
    # pandas reads empty CSV fields as NaN.
    error_not_blank = df["error"].notna() & (df["error"].astype(str).str.strip() != "")
    df["failed"] = (df["status"] != "done") | error_not_blank

    # Step 4: A run is "used" if it did not fail and voxels & median_s are finite
    df["used"] = (~df["failed"]) & df["finite_voxels"] & df["finite_median"]

    # Step 5: Group by (model, task) and build result dicts
    results = []

    for (model, task), grp in df.groupby(["model", "task"], sort=False):
        used = grp[grp["used"]]
        failed = grp[grp["failed"]]

        n_used = len(used)
        n_excluded = len(grp) - n_used

        # largest_ok_voxels
        largest_ok_voxels = float(used["voxels"].max()) if n_used > 0 else None

        # smallest_failed_voxels (among failed runs with finite voxels)
        failed_finite = failed[failed["finite_voxels"]]
        smallest_failed_voxels = float(failed_finite["voxels"].min()) if len(failed_finite) > 0 else None

        # OLS fit: median_s = a + b * voxels
        # Requires at least 2 different image sizes among used runs
        if n_used >= 2 and used["voxels"].nunique() >= 2:
            x = used["voxels"].to_numpy(dtype=float)
            y = used["median_s"].to_numpy(dtype=float)
            # np.polyfit degree 1 returns [slope, intercept]
            b, a = np.polyfit(x, y, 1)
            fixed_s = float(a)
            s_per_voxel = float(b)

            # gpu_hours_per_tb
            # b is seconds per voxel.
            # bytes_per_voxel = median(bytes / voxels) over used runs with finite bytes
            used_with_bytes = used[used["finite_bytes"]]
            if len(used_with_bytes) > 0:
                ratios = (used_with_bytes["bytes"] / used_with_bytes["voxels"]).to_numpy(dtype=float)
                # Filter out non-finite ratios (e.g. voxels == 0)
                ratios = ratios[np.isfinite(ratios)]
                if len(ratios) > 0:
                    bytes_per_voxel = float(np.median(ratios))
                    if bytes_per_voxel > 0:
                        gpu_hours_per_tb = b * 1e12 / (bytes_per_voxel * 3600)
                    else:
                        gpu_hours_per_tb = None
                else:
                    gpu_hours_per_tb = None
            else:
                gpu_hours_per_tb = None
        else:
            fixed_s = None
            s_per_voxel = None
            gpu_hours_per_tb = None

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

    # Sort by model, then task
    results.sort(key=lambda d: (d["model"], d["task"]))

    return results
