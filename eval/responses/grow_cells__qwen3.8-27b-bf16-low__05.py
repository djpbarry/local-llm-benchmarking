"""Estimate whole cells from segmented nuclei by growing each nucleus outwards."""

import numpy as np
from scipy.ndimage import distance_transform_edt


def grow_cells(nuclei, distance_um, pixel_size_um):
    """
    Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D ndarray of int
        Label image where each nucleus has a positive label and 0 is background.
    distance_um : float
        Maximum distance (in micrometres) to grow from a nucleus.
    pixel_size_um : tuple of (float, float)
        Pixel size in micrometres as (row_spacing, column_spacing).

    Returns
    -------
    cells : 2D ndarray of int
        Cell label image with the same shape as ``nuclei``.
    table : list of dict
        One dictionary per nucleus (sorted by label) with keys:
        ``label``, ``nucleus_area_um2``, ``cell_area_um2``,
        ``touches_edge``, ``neighbours``.
    """
    rows, cols = nuclei.shape
    row_spacing, col_spacing = pixel_size_um

    unique_labels = np.unique(nuclei)
    unique_labels = unique_labels[unique_labels > 0]

    if len(unique_labels) == 0:
        return np.zeros_like(nuclei), []

    # Binary mask: True where nucleus, False where background
    mask = nuclei > 0

    # distance_transform_edt computes, for each non-zero pixel, the distance
    # to the nearest zero pixel.  We pass ~mask so that background pixels
    # (non-zero / True) get the distance to the nearest nucleus pixel (zero / False).
    # sampling scales the metric so the result is in micrometres.
    distances, indices = distance_transform_edt(
        ~mask, sampling=(row_spacing, col_spacing), return_indices=True
    )

    # Start with a copy of the nuclei labels
    cells = nuclei.copy()

    # Background pixels within the growth distance get the label of the
    # nearest nucleus pixel.
    bg_within = (nuclei == 0) & (distances <= distance_um)

    if np.any(bg_within):
        nearest_row_idx, nearest_col_idx = indices
        nearest_labels = nuclei[nearest_row_idx, nearest_col_idx]
        cells[bg_within] = nearest_labels[bg_within]

    # Pixel area in square micrometres
    pixel_area = row_spacing * col_spacing

    # Build the per-nucleus table
    table = []

    for label in sorted(unique_labels):
        # Areas
        nucleus_pixels = int(np.sum(nuclei == label))
        nucleus_area = nucleus_pixels * pixel_area

        cell_mask = cells == label
        cell_pixels = int(np.sum(cell_mask))
        cell_area = cell_pixels * pixel_area

        # Touches edge
        touches_edge = bool(
            np.any(cell_mask[0, :])
            or np.any(cell_mask[-1, :])
            or np.any(cell_mask[:, 0])
            or np.any(cell_mask[:, -1])
        )

        # Neighbours via 4-connectivity
        neighbours = set()

        # For each direction, create a mask of positions immediately adjacent
        # to the current cell, then look up which labels occupy those positions.

        # Above: positions (i-1, j) where cell_mask[i, j] is True
        above = np.zeros_like(cell_mask)
        above[:-1, :] = cell_mask[1:, :]
        found = cells[above & (cells != label) & (cells > 0)]
        neighbours.update(found.tolist())

        # Below: positions (i+1, j) where cell_mask[i, j] is True
        below = np.zeros_like(cell_mask)
        below[1:, :] = cell_mask[:-1, :]
        found = cells[below & (cells != label) & (cells > 0)]
        neighbours.update(found.tolist())

        # Left: positions (i, j-1) where cell_mask[i, j] is True
        left = np.zeros_like(cell_mask)
        left[:, :-1] = cell_mask[:, 1:]
        found = cells[left & (cells != label) & (cells > 0)]
        neighbours.update(found.tolist())

        # Right: positions (i, j+1) where cell_mask[i, j] is True
        right = np.zeros_like(cell_mask)
        right[:, 1:] = cell_mask[:, :-1]
        found = cells[right & (cells != label) & (cells > 0)]
        neighbours.update(found.tolist())

        table.append({
            'label': int(label),
            'nucleus_area_um2': nucleus_area,
            'cell_area_um2': cell_area,
            'touches_edge': touches_edge,
            'neighbours': sorted(neighbours),
        })

    return cells, table
