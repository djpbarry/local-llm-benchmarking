"""Module for estimating whole cells from segmented nuclei by growing each nucleus outwards."""

import numpy as np
from scipy.ndimage import distance_transform_edt


def grow_cells(nuclei, distance_um, pixel_size_um):
    """Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D numpy integer array
        Labeled nuclei. 0 is background. Labels may have gaps.
    distance_um : float
        How far to grow, in micrometres.
    pixel_size_um : tuple of (float, float)
        Pixel size in micrometres as (row spacing, column spacing).

    Returns
    -------
    cells : 2D numpy integer array
        Same shape as nuclei, with cells grown.
    table : list of dict
        One dict per nucleus, sorted by label.
    """
    shape = nuclei.shape

    labels = np.unique(nuclei)
    labels = labels[labels > 0]

    if len(labels) == 0:
        return np.zeros(shape, dtype=nuclei.dtype), []

    row_spacing, col_spacing = pixel_size_um

    # Binary mask of nucleus pixels (non-zero -> 1)
    binary_mask = (nuclei > 0).astype(np.uint8)

    # Exact Euclidean distance transform with anisotropic pixel spacing.
    # dist[r, c] gives the distance in micrometres from pixel (r,c) to the
    # nearest nucleus-pixel centre.
    # indices[0][r,c], indices[1][r,c] give the (row, col) of that nearest
    # nucleus pixel.
    dist, indices = distance_transform_edt(
        binary_mask,
        sampling=(row_spacing, col_spacing),
        return_indices=True,
    )

    # Start with the original nuclei labels
    cells = nuclei.copy()

    # Background pixels within distance_um are assigned to the nearest nucleus
    bg_mask = (nuclei == 0)
    grow_mask = bg_mask & (dist <= distance_um)
    if grow_mask.any():
        cells[grow_mask] = nuclei[indices[0][grow_mask], indices[1][grow_mask]]

    # --- Build the table ---
    area_per_pixel = row_spacing * col_spacing
    neighbour_sets = {int(lbl): set() for lbl in labels}

    # Vectorised neighbour detection via 4-connected adjacency
    all_pairs = []

    # Horizontal: compare (r, c) with (r, c+1)
    if shape[1] > 1:
        h_left = cells[:, :-1]
        h_right = cells[:, 1:]
        h_mask = (h_left != h_right) & (h_left > 0) & (h_right > 0)
        if h_mask.any():
            all_pairs.append(np.column_stack((h_left[h_mask], h_right[h_mask])))

    # Vertical: compare (r, c) with (r+1, c)
    if shape[0] > 1:
        v_up = cells[:-1, :]
        v_down = cells[1:, :]
        v_mask = (v_up != v_down) & (v_up > 0) & (v_down > 0)
        if v_mask.any():
            all_pairs.append(np.column_stack((v_up[v_mask], v_down[v_mask])))

    if all_pairs:
        all_pairs = np.vstack(all_pairs)
        unique_pairs = np.unique(all_pairs, axis=0)
        for l1, l2 in unique_pairs:
            neighbour_sets[int(l1)].add(int(l2))
            neighbour_sets[int(l2)].add(int(l1))

    table = []
    for label in sorted(labels):
        label = int(label)

        nucleus_count = int(np.sum(nuclei == label))
        cell_count = int(np.sum(cells == label))

        nucleus_area = nucleus_count * area_per_pixel
        cell_area = cell_count * area_per_pixel

        cell_mask = (cells == label)
        touches_edge = bool(
            cell_mask[0, :].any()
            or cell_mask[-1, :].any()
            or cell_mask[:, 0].any()
            or cell_mask[:, -1].any()
        )

        table.append({
            'label': label,
            'nucleus_area_um2': float(nucleus_area),
            'cell_area_um2': float(cell_area),
            'touches_edge': touches_edge,
            'neighbours': sorted(neighbour_sets[label]),
        })

    return cells, table
