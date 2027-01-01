import numpy as np
from scipy.spatial import cKDTree


def grow_cells(nuclei, distance_um, pixel_size_um):
    """Estimate whole cells from segmented nuclei by growing each nucleus outwards.

    Parameters
    ----------
    nuclei : 2D numpy int array
        Label image where 0 is background and positive values are nucleus labels.
    distance_um : float
        How far to grow each nucleus, in micrometres.
    pixel_size_um : tuple of (float, float)
        Pixel size as (row spacing, column spacing) in micrometres.

    Returns
    -------
    tuple : (cells, table)
        cells : 2D numpy int array with the same shape as nuclei.
        table : list of dicts, one per nucleus, sorted by label.
    """
    rs, cs = pixel_size_um
    cells = nuclei.copy()

    unique_labels = np.unique(nuclei)
    unique_labels = unique_labels[unique_labels > 0]

    if len(unique_labels) == 0:
        return cells, []

    # Get background pixel coordinates
    bg_mask = (nuclei == 0)
    bg_coords = np.argwhere(bg_mask)  # shape (n_bg, 2)

    if len(bg_coords) == 0:
        table = _make_table(cells, nuclei, rs, cs)
        return cells, table

    # Get nucleus pixel coordinates and labels
    nuc_mask = (nuclei > 0)
    nuc_coords = np.argwhere(nuc_mask)  # shape (n_nuc, 2)
    nuc_labels = nuclei[nuc_mask]  # shape (n_nuc,)

    # Convert to micrometre coordinates (centre of each pixel)
    nuc_um = np.column_stack([nuc_coords[:, 0] * rs, nuc_coords[:, 1] * cs])
    bg_um = np.column_stack([bg_coords[:, 0] * rs, bg_coords[:, 1] * cs])

    # Build k-d tree on nucleus pixels in µm space
    tree = cKDTree(nuc_um)

    # For each background pixel, find the nearest nucleus pixel
    distances, indices = tree.query(bg_um)

    # Assign the label of the nearest nucleus if within distance_um
    within = distances <= distance_um
    if np.any(within):
        idxs = np.where(within)[0]
        rows = bg_coords[idxs, 0]
        cols = bg_coords[idxs, 1]
        cells[rows, cols] = nuc_labels[indices[idxs]]

    table = _make_table(cells, nuclei, rs, cs)
    return cells, table


def _make_table(cells, nuclei, rs, cs):
    """Build the list of per-cell property dictionaries."""
    area_per_pixel = rs * cs
    unique_labels = np.unique(cells)
    unique_labels = unique_labels[unique_labels > 0]

    table = []
    for lab in sorted(unique_labels):
        cell_mask = (cells == lab)
        nucleus_mask = (nuclei == lab)

        cell_area = float(np.sum(cell_mask) * area_per_pixel)
        nucleus_area = float(np.sum(nucleus_mask) * area_per_pixel)

        # Does any pixel of this cell lie on the image boundary?
        touches_edge = (
            np.any(cell_mask[0, :]) or
            np.any(cell_mask[-1, :]) or
            np.any(cell_mask[:, 0]) or
            np.any(cell_mask[:, -1])
        )

        neighbours = _find_neighbours(cells, lab)

        table.append({
            'label': int(lab),
            'nucleus_area_um2': nucleus_area,
            'cell_area_um2': cell_area,
            'touches_edge': bool(touches_edge),
            'neighbours': neighbours,
        })

    return table


def _find_neighbours(cells, lab):
    """Return a sorted list of labels of cells that share a side with cell *lab*."""
    neighbours = set()
    cell_mask = (cells == lab)
    rows, cols = cells.shape

    for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        # Restrict to the sub-region where the neighbour offset stays in-bounds
        i_start = max(0, -di)
        i_end = min(rows, rows - di)
        j_start = max(0, -dj)
        j_end = min(cols, cols - dj)

        sub_cell = cell_mask[i_start:i_end, j_start:j_end]
        sub_neighbor = cells[i_start + di:i_end + di, j_start + dj:j_end + dj]

        overlap = sub_cell & (sub_neighbor > 0) & (sub_neighbor != lab)
        if np.any(overlap):
            for lbl in np.unique(sub_neighbor[overlap]):
                neighbours.add(int(lbl))

    return sorted(neighbours)
