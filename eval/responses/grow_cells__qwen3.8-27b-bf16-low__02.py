import numpy as np
from scipy.ndimage import distance_transform_edt


def grow_cells(nuclei, distance_um, pixel_size_um):
    """Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D numpy integer array
        Labeled nuclei array (0 = background, positive integers = nucleus labels).
    distance_um : float
        How far to grow, in micrometres.
    pixel_size_um : tuple of float
        (row_spacing, column_spacing) in micrometres.

    Returns
    -------
    cells : 2D numpy integer array
        Same shape and labels as *nuclei*, with grown cell regions.
    table : list of dict
        One entry per nucleus (sorted by label) with keys
        'label', 'nucleus_area_um2', 'cell_area_um2', 'touches_edge', 'neighbours'.
    """
    shape = nuclei.shape
    labels = np.unique(nuclei)
    labels = labels[labels > 0]

    if len(labels) == 0:
        return np.zeros_like(nuclei), []

    cells = nuclei.copy()
    background = (nuclei == 0)

    # Minimum distance from every background pixel to the nearest nucleus pixel (µm)
    binary_mask = (nuclei > 0).astype(np.float64)
    min_dist, _ = distance_transform_edt(binary_mask, sampling=pixel_size_um)

    # Background pixels that are within distance_um of at least one nucleus
    reachable = background & (min_dist <= distance_um)

    if np.any(reachable):
        best_dist = np.full(shape, np.inf, dtype=np.float64)
        best_label = np.zeros(shape, dtype=nuclei.dtype)

        for label in labels:
            mask = (nuclei == label).astype(np.float64)
            dist, _ = distance_transform_edt(mask, sampling=pixel_size_um)

            update = reachable & (dist < best_dist)
            if np.any(update):
                best_dist[update] = dist[update]
                best_label[update] = label

        cells[best_label > 0] = best_label[best_label > 0]

    # ---- Build the summary table ----
    pixel_area = pixel_size_um[0] * pixel_size_um[1]
    table = []

    for label in labels:
        cell_mask = (cells == label)
        nucleus_mask = (nuclei == label)

        nucleus_area = float(nucleus_mask.sum()) * pixel_area
        cell_area = float(cell_mask.sum()) * pixel_area

        touches_edge = bool(
            cell_mask[0, :].any()
            or cell_mask[-1, :].any()
            or cell_mask[:, 0].any()
            or cell_mask[:, -1].any()
        )

        # Find neighbouring cells (4-connectivity: share at least one full side)
        neighbours = set()
        nr, nc = shape

        if nr > 1:
            # Up: pixel (i, j) in cell -> check cells[i-1, j]
            adj = cells[:-1, :][cell_mask[1:, :]]
            for l in np.unique(adj):
                if l > 0 and l != label:
                    neighbours.add(int(l))
            # Down: pixel (i, j) in cell -> check cells[i+1, j]
            adj = cells[1:, :][cell_mask[:-1, :]]
            for l in np.unique(adj):
                if l > 0 and l != label:
                    neighbours.add(int(l))

        if nc > 1:
            # Left: pixel (i, j) in cell -> check cells[i, j-1]
            adj = cells[:, :-1][cell_mask[:, 1:]]
            for l in np.unique(adj):
                if l > 0 and l != label:
                    neighbours.add(int(l))
            # Right: pixel (i, j) in cell -> check cells[i, j+1]
            adj = cells[:, 1:][cell_mask[:, :-1]]
            for l in np.unique(adj):
                if l > 0 and l != label:
                    neighbours.add(int(l))

        table.append({
            'label': int(label),
            'nucleus_area_um2': nucleus_area,
            'cell_area_um2': cell_area,
            'touches_edge': touches_edge,
            'neighbours': sorted(neighbours),
        })

    return cells, table
