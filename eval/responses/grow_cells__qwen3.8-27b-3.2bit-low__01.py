import numpy as np
from scipy.ndimage import distance_transform_edt, binary_dilation


def grow_cells(nuclei, distance_um, pixel_size_um):
    """Grow nuclei into cells by expanding each nucleus outward.

    Parameters
    ----------
    nuclei : np.ndarray
        2D integer array where each positive label identifies a nucleus
        and 0 is background.
    distance_um : float
        Maximum growth distance in micrometres.
    pixel_size_um : tuple of float
        (row_spacing, col_spacing) in micrometres.

    Returns
    -------
    cells : np.ndarray
        Integer array with the same shape and labels as *nuclei*,
        where background pixels within *distance_um* of a nucleus are
        assigned to that nucleus.
    table : list of dict
        One entry per nucleus (sorted by label) with area, edge-touching,
        and neighbour information.
    """
    row_spacing, col_spacing = pixel_size_um
    sampling = (row_spacing, col_spacing)
    shape = nuclei.shape

    all_labels = np.unique(nuclei)
    labels = all_labels[all_labels > 0]

    if len(labels) == 0:
        cells = np.zeros(shape, dtype=nuclei.dtype)
        return cells, []

    # Compute the per-nucleus distance transform and track the closest nucleus
    min_dist = np.full(shape, np.inf, dtype=np.float64)
    min_label = np.zeros(shape, dtype=nuclei.dtype)

    for label in labels:
        mask = (nuclei == label)
        dist = distance_transform_edt(mask, sampling=sampling)

        # Update where this nucleus is strictly closer
        update = dist < min_dist
        min_dist[update] = dist[update]
        min_label[update] = label

    # Assign background pixels that are within distance_um of a nucleus
    cells = nuclei.copy()
    background = (nuclei == 0)
    assign_mask = background & (min_dist <= distance_um)
    cells[assign_mask] = min_label[assign_mask]

    # Build the per-nucleus table
    table = []
    structure = np.array([[0, 1, 0],
                          [1, 1, 1],
                          [0, 1, 0]], dtype=np.uint8)

    for label in sorted(labels):
        nucleus_mask = (nuclei == label)
        cell_mask = (cells == label)

        nucleus_area_um2 = np.sum(nucleus_mask) * row_spacing * col_spacing
        cell_area_um2 = np.sum(cell_mask) * row_spacing * col_spacing

        # Does the cell touch the image border?
        touches_edge = (
            np.any(cell_mask[0, :]) or
            np.any(cell_mask[-1, :]) or
            np.any(cell_mask[:, 0]) or
            np.any(cell_mask[:, -1])
        )

        # Find neighbouring cells (sharing at least one pixel side)
        dilated = binary_dilation(cell_mask, structure=structure)
        neighbour_pixels = dilated & ~cell_mask
        neighbour_labels = np.unique(cells[neighbour_pixels])
        neighbour_labels = neighbour_labels[neighbour_labels > 0]
        neighbour_labels = neighbour_labels[neighbour_labels != label]

        table.append({
            'label': int(label),
            'nucleus_area_um2': float(nucleus_area_um2),
            'cell_area_um2': float(cell_area_um2),
            'touches_edge': bool(touches_edge),
            'neighbours': sorted(neighbour_labels.tolist()),
        })

    return cells, table
