"""Estimate whole cells from segmented nuclei by growing each nucleus outwards."""

import numpy as np
from scipy import ndimage


def grow_cells(nuclei, distance_um, pixel_size_um):
    """
    Estimate whole cells from segmented nuclei.

    Parameters
    ----------
    nuclei : 2D np.ndarray (int)
        Segmented nuclei with positive integer labels. 0 is background.
        Labels may have gaps.
    distance_um : float
        How far to grow each nucleus, in micrometres.
    pixel_size_um : tuple of (float, float)
        (row spacing, column spacing) in micrometres.

    Returns
    -------
    cells : 2D np.ndarray (int)
        Integer array with same shape and labels as ``nuclei``, plus grown
        background pixels assigned to the nearest nucleus.
    table : list of dict
        One dictionary per nucleus (sorted by label) with keys:
        label, nucleus_area_um2, cell_area_um2, touches_edge, neighbours.
    """
    rows, cols = nuclei.shape
    cells = nuclei.copy()

    unique_labels = np.unique(nuclei)
    unique_labels = unique_labels[unique_labels > 0]

    if len(unique_labels) == 0:
        return cells, []

    row_spacing, col_spacing = float(pixel_size_um[0]), float(pixel_size_um[1])
    sampling = (row_spacing, col_spacing)
    pixel_area = row_spacing * col_spacing

    # --- Grow: find the nearest nucleus for every pixel ---
    min_dist = np.full((rows, cols), np.inf, dtype=np.float64)
    assigned_label = np.zeros((rows, cols), dtype=np.int64)

    for label in unique_labels:
        # 0 at pixels belonging to this nucleus, 1 everywhere else.
        # distance_transform_edt returns, for each pixel, the distance to the
        # nearest zero-valued pixel (i.e. the nearest pixel of this nucleus).
        mask = (nuclei != label).astype(np.uint8)
        dist = ndimage.distance_transform_edt(mask, sampling=sampling)
        better = dist < min_dist
        if np.any(better):
            min_dist[better] = dist[better]
            assigned_label[better] = label

    # Assign background pixels whose nearest nucleus is within range.
    bg = (nuclei == 0)
    in_range = bg & (min_dist <= distance_um)
    cells[in_range] = assigned_label[in_range]

    # --- Build the summary table ---
    neighbour_pairs = _find_neighbours(cells)

    neighbours_dict = {int(l): set() for l in unique_labels}
    for a, b in neighbour_pairs:
        neighbours_dict[a].add(b)
        neighbours_dict[b].add(a)

    table = []
    for label in sorted(unique_labels):
        label_int = int(label)
        nucleus_count = int(np.sum(nuclei == label))
        cell_count = int(np.sum(cells == label))

        cell_mask = (cells == label)
        touches = bool(
            np.any(cell_mask[0, :])
            or np.any(cell_mask[-1, :])
            or np.any(cell_mask[:, 0])
            or np.any(cell_mask[:, -1])
        )

        table.append(
            {
                "label": label_int,
                "nucleus_area_um2": nucleus_count * pixel_area,
                "cell_area_um2": cell_count * pixel_area,
                "touches_edge": touches,
                "neighbours": sorted(neighbours_dict[label_int]),
            }
        )

    return cells, table


def _find_neighbours(cells):
    """
    Return a set of (label_a, label_b) tuples (a < b) for every pair of cell
    labels that share at least one pixel edge (4-connectivity).
    """
    all_pairs = []

    # Horizontal edges: (i, j) adjacent to (i, j+1)
    if cells.shape[1] > 1:
        left = cells[:, :-1].ravel()
        right = cells[:, 1:].ravel()
        mask = (left > 0) & (right > 0) & (left != right)
        if np.any(mask):
            a = np.minimum(left[mask].astype(np.int64), right[mask].astype(np.int64))
            b = np.maximum(left[mask].astype(np.int64), right[mask].astype(np.int64))
            all_pairs.append(np.column_stack([a, b]))

    # Vertical edges: (i, j) adjacent to (i+1, j)
    if cells.shape[0] > 1:
        up = cells[:-1, :].ravel()
        down = cells[1:, :].ravel()
        mask = (up > 0) & (down > 0) & (up != down)
        if np.any(mask):
            a = np.minimum(up[mask].astype(np.int64), down[mask].astype(np.int64))
            b = np.maximum(up[mask].astype(np.int64), down[mask].astype(np.int64))
            all_pairs.append(np.column_stack([a, b]))

    if not all_pairs:
        return set()

    all_pairs = np.vstack(all_pairs)
    unique_pairs = np.unique(all_pairs, axis=0)

    return set((int(p[0]), int(p[1])) for p in unique_pairs)
