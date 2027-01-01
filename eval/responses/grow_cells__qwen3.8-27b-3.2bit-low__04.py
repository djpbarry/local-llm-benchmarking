"""Estimate whole cells from segmented nuclei by growing each nucleus outwards."""

import numpy as np
from scipy.ndimage import distance_transform_edt, binary_dilation


def grow_cells(nuclei, distance_um, pixel_size_um):
    """Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D NumPy integer array
        Labeled nuclei. 0 is background. Labels may have gaps.
    distance_um : float
        How far to grow, in micrometres.
    pixel_size_um : tuple of (row_spacing, col_spacing)
        Pixel size in micrometres (anisotropic).

    Returns
    -------
    cells : 2D integer array, same shape and labels as nuclei
    table : list of dict, one per nucleus sorted by label
    """
    row_spacing, col_spacing = pixel_size_um
    shape = nuclei.shape
    dtype = nuclei.dtype

    unique_labels = np.unique(nuclei)
    unique_labels = unique_labels[unique_labels > 0]

    if len(unique_labels) == 0:
        return np.zeros(shape, dtype=dtype), []

    sampling = (row_spacing, col_spacing)
    bg_mask = (nuclei == 0)

    # For each background pixel, find the nearest nucleus pixel and its label.
    # Iterate over each nucleus and compute the EDT to that nucleus.
    min_dist = np.full(shape, np.inf, dtype=np.float64)
    min_label = np.zeros(shape, dtype=dtype)

    for lab in unique_labels:
        # Binary image: 0 at this nucleus, 1 everywhere else.
        img = np.ones(shape, dtype=np.float64)
        img[nuclei == lab] = 0.0

        dist = distance_transform_edt(img, sampling=sampling)

        # Update where this nucleus is strictly closer (first wins ties).
        better = bg_mask & (dist < min_dist)
        min_dist[better] = dist[better]
        min_label[better] = lab

    # Assign background pixels that are within distance_um of a nucleus.
    grow_mask = bg_mask & (min_dist <= distance_um)

    cells = nuclei.copy()
    cells[grow_mask] = min_label[grow_mask]

    # Build the per-nucleus table.
    table = []
    pixel_area = row_spacing * col_spacing
    # 4-connected structure (no diagonals)
    neigh_struct = np.array([[0, 1, 0],
                             [1, 1, 1],
                             [0, 1, 0]], dtype=np.uint8)

    for lab in sorted(unique_labels):
        nucleus_mask = (nuclei == lab)
        nucleus_area = float(nucleus_mask.sum()) * pixel_area

        cell_mask = (cells == lab)
        cell_area = float(cell_mask.sum()) * pixel_area

        # touches_edge: any cell pixel in first/last row or column
        touches = bool(cell_mask[0, :].any()
                        or cell_mask[-1, :].any()
                        or cell_mask[:, 0].any()
                        or cell_mask[:, -1].any())

        # neighbours: cells sharing a side (4-connected)
        dilated = binary_dilation(cell_mask, structure=neigh_struct)
        boundary = dilated & ~cell_mask
        nbr_labels = np.unique(cells[boundary])
        nbr_labels = nbr_labels[(nbr_labels > 0) & (nbr_labels != lab)]
        neighbours = sorted(nbr_labels.tolist())

        table.append({
            'label': int(lab),
            'nucleus_area_um2': nucleus_area,
            'cell_area_um2': cell_area,
            'touches_edge': touches,
            'neighbours': neighbours,
        })

    return cells, table
