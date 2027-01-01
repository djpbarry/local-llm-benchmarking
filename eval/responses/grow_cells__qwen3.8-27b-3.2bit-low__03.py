import numpy as np
from scipy.ndimage import distance_transform_edt


def grow_cells(nuclei, distance_um, pixel_size_um):
    """
    Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D NumPy integer array
        Label image where each positive integer is a nucleus and 0 is background.
    distance_um : float
        How far to grow in micrometres.
    pixel_size_um : tuple of (float, float)
        (row spacing, column spacing) in micrometres.

    Returns
    -------
    cells : 2D NumPy integer array, same shape as nuclei
    table : list of dicts, one per nucleus sorted by label
    """
    row_spacing, col_spacing = pixel_size_um
    shape = nuclei.shape

    if np.all(nuclei == 0):
        return np.zeros(shape, dtype=nuclei.dtype), []

    # Binary image: 0 at nucleus pixels, 1 at background pixels
    binary = (nuclei == 0).astype(np.uint8)

    # Distance to nearest nucleus pixel (0 in binary) for every pixel.
    # sampling makes the units micrometres.
    distances, indices = distance_transform_edt(
        binary,
        sampling=(row_spacing, col_spacing),
        return_indices=True,
    )

    cells = nuclei.copy()

    # Background pixels within the allowed distance get the nearest nucleus label
    bg_mask = nuclei == 0
    within = bg_mask & (distances <= distance_um)

    if np.any(within):
        nearest_labels = nuclei[indices[0], indices[1]]
        cells[within] = nearest_labels[within]

    # Build the metadata table
    unique_labels = sorted(set(int(l) for l in nuclei[nuclei > 0].flat))
    table = []

    for label in unique_labels:
        nucleus_mask = nuclei == label
        cell_mask = cells == label

        pixel_area = row_spacing * col_spacing
        nucleus_area_um2 = float(np.count_nonzero(nucleus_mask) * pixel_area)
        cell_area_um2 = float(np.count_nonzero(cell_mask) * pixel_area)

        # touches_edge
        touches_edge = (
            np.any(cell_mask[0, :]) or
            np.any(cell_mask[-1, :]) or
            np.any(cell_mask[:, 0]) or
            np.any(cell_mask[:, -1])
        )

        # neighbours: 4-connected (side-sharing) neighbours
        neighbours_set = set()

        # Build a dilated version of cell_mask (one pixel in each of 4 directions)
        dilated = np.zeros(shape, dtype=bool)
        nrows, ncols = shape
        if nrows > 1:
            dilated[1:, :] |= cell_mask[:-1, :]
            dilated[:-1, :] |= cell_mask[1:, :]
        if ncols > 1:
            dilated[:, 1:] |= cell_mask[:, :-1]
            dilated[:, :-1] |= cell_mask[:, 1:]

        # Pixels in dilated but not in cell_mask are adjacent to this cell
        border = dilated & ~cell_mask
        border_labels = cells[border]
        for lbl in border_labels:
            if lbl != label and lbl != 0:
                neighbours_set.add(int(lbl))

        table.append({
            'label': label,
            'nucleus_area_um2': nucleus_area_um2,
            'cell_area_um2': cell_area_um2,
            'touches_edge': bool(touches_edge),
            'neighbours': sorted(neighbours_set),
        })

    return cells, table
