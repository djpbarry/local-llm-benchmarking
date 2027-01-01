import numpy as np
from scipy.ndimage import distance_transform_edt


def grow_cells(nuclei, distance_um, pixel_size_um):
    """
    Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D numpy integer array
        Labeled nuclei. 0 is background. Labels may have gaps.
    distance_um : float
        Maximum growth distance in micrometres.
    pixel_size_um : tuple of (float, float)
        Pixel size in micrometres as (row spacing, column spacing).

    Returns
    -------
    cells : 2D numpy integer array, same shape as nuclei
    table : list of dict, one per nucleus sorted by label
    """
    row_spacing, col_spacing = pixel_size_um
    pixel_area = row_spacing * col_spacing

    # Get unique positive labels
    labels = np.unique(nuclei)
    labels = labels[labels > 0]

    if len(labels) == 0:
        return np.zeros_like(nuclei, dtype=nuclei.dtype), []

    # Build input for the distance transform:
    #   0 at nucleus pixels (targets), 1 at background (where we measure distance)
    dt_input = (nuclei == 0).astype(np.float64)

    # Anisotropic Euclidean distance transform
    distances, indices = distance_transform_edt(
        dt_input,
        sampling=(row_spacing, col_spacing),
        return_indices=True,
    )

    # nearest_labels[i, j] = label of the nucleus pixel closest to pixel (i, j)
    nearest_rows, nearest_cols = indices
    nearest_labels = nuclei[nearest_rows, nearest_cols]

    # Build the output cells array
    cells = nuclei.copy()

    # Background pixels within the growth distance take the nearest nucleus label
    bg_mask = (nuclei == 0)
    within = bg_mask & (distances <= distance_um)
    cells[within] = nearest_labels[within]

    # --- Build the per-cell table ---
    n_rows, n_cols = nuclei.shape
    table = []

    for lbl in sorted(labels):
        nucleus_mask = (nuclei == lbl)
        cell_mask = (cells == lbl)

        nucleus_area = float(np.count_nonzero(nucleus_mask)) * pixel_area
        cell_area = float(np.count_nonzero(cell_mask)) * pixel_area

        # Does any cell pixel sit on the image border?
        touches_edge = bool(
            np.any(cell_mask[0, :])
            or np.any(cell_mask[-1, :])
            or np.any(cell_mask[:, 0])
            or np.any(cell_mask[:, -1])
        )

        # 4-connected neighbours (side-sharing only)
        neighbour_arrays = []
        if n_rows > 1:
            # Pixels directly above this cell's pixels
            neighbour_arrays.append(cells[:-1, :][cell_mask[1:, :]])
            # Pixels directly below this cell's pixels
            neighbour_arrays.append(cells[1:, :][cell_mask[:-1, :]])
        if n_cols > 1:
            # Pixels directly to the left
            neighbour_arrays.append(cells[:, :-1][cell_mask[:, 1:]])
            # Pixels directly to the right
            neighbour_arrays.append(cells[:, 1:][cell_mask[:, :-1]])

        if neighbour_arrays:
            all_nb = np.concatenate(neighbour_arrays)
            all_nb = all_nb[(all_nb > 0) & (all_nb != lbl)]
            neighbours = sorted(set(all_nb.tolist()))
        else:
            neighbours = []

        table.append(
            {
                "label": int(lbl),
                "nucleus_area_um2": nucleus_area,
                "cell_area_um2": cell_area,
                "touches_edge": touches_edge,
                "neighbours": neighbours,
            }
        )

    return cells, table
