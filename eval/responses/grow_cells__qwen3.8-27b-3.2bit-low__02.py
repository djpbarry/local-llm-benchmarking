"""Estimate whole cells from segmented nuclei by growing each nucleus outwards."""

import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation


def grow_cells(nuclei, distance_um, pixel_size_um):
    """
    Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D numpy integer array
        Labeled nuclei. 0 is background; positive integers are nucleus labels.
    distance_um : float
        Maximum growth distance in micrometres.
    pixel_size_um : tuple of (float, float)
        Pixel size in micrometres as (row_spacing, column_spacing).

    Returns
    -------
    cells : 2D numpy integer array
        Grown cells with the same shape and labels as *nuclei*.
    table : list of dict
        One dictionary per nucleus (sorted by label) with keys:
        label, nucleus_area_um2, cell_area_um2, touches_edge, neighbours.
    """
    nuclei = np.asarray(nuclei)
    row_spacing, col_spacing = pixel_size_um
    h, w = nuclei.shape

    # Identify nucleus pixels
    nuc_rows, nuc_cols = np.where(nuclei > 0)

    if len(nuc_rows) == 0:
        return np.zeros_like(nuclei, dtype=int), []

    # Build a k-d tree in micrometre coordinates
    nuc_points = np.column_stack([
        nuc_rows.astype(np.float64) * row_spacing,
        nuc_cols.astype(np.float64) * col_spacing,
    ])
    nuc_labels = nuclei[nuc_rows, nuc_cols]
    tree = cKDTree(nuc_points)

    # Grow: assign each background pixel to its nearest nucleus if within range
    cells = nuclei.copy()
    bg_rows, bg_cols = np.where(nuclei == 0)

    if len(bg_rows) > 0:
        bg_points = np.column_stack([
            bg_rows.astype(np.float64) * row_spacing,
            bg_cols.astype(np.float64) * col_spacing,
        ])
        dist, idx = tree.query(bg_points)

        valid = dist <= distance_um
        if np.any(valid):
            cells[bg_rows[valid], bg_cols[valid]] = nuc_labels[idx[valid]]

    # Build the metadata table
    table = _build_table(cells, nuclei, pixel_size_um)
    return cells, table


def _build_table(cells, nuclei, pixel_size_um):
    """Construct the per-nucleus metadata table."""
    row_spacing, col_spacing = pixel_size_um
    pixel_area = row_spacing * col_spacing

    labels = sorted(int(x) for x in np.unique(nuclei[nuclei > 0]))

    # 4-connected structuring element for side-sharing adjacency
    cross = np.array([[0, 1, 0],
                      [1, 1, 1],
                      [0, 1, 0]])

    table = []
    for label in labels:
        nucleus_mask = nuclei == label
        cell_mask = cells == label

        nucleus_area_um2 = float(nucleus_mask.sum() * pixel_area)
        cell_area_um2 = float(cell_mask.sum() * pixel_area)

        # Does the cell touch the image border?
        touches_edge = bool(
            cell_mask[0, :].any()
            or cell_mask[-1, :].any()
            or cell_mask[:, 0].any()
            or cell_mask[:, -1].any()
        )

        # Neighbours: different cell labels that share a side (4-adjacency)
        dilated = binary_dilation(cell_mask, structure=cross)
        adjacent_pixels = dilated & ~cell_mask
        neighbour_set = set(int(x) for x in cells[adjacent_pixels].ravel())
        neighbour_set.discard(label)
        neighbour_set.discard(0)

        table.append({
            "label": label,
            "nucleus_area_um2": nucleus_area_um2,
            "cell_area_um2": cell_area_um2,
            "touches_edge": touches_edge,
            "neighbours": sorted(neighbour_set),
        })

    return table
