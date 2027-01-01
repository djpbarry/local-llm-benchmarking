# Based on expand_nuclei in CellSurvey/cellsurvey/segmentation.py, for label images
import numpy as np
from scipy.ndimage import distance_transform_edt


def grow_cells(nuclei, distance_um, pixel_size_um):
    nuclei = np.asarray(nuclei)
    ids = [int(i) for i in np.unique(nuclei) if i != 0]
    if not ids:
        return np.zeros_like(nuclei), []
    distance, (rows, cols) = distance_transform_edt(
        nuclei == 0, sampling=pixel_size_um, return_indices=True
    )
    cells = np.where(distance <= distance_um, nuclei[rows, cols], 0).astype(nuclei.dtype)

    neighbours = {i: set() for i in ids}
    for a, b in ((cells[:-1], cells[1:]), (cells[:, :-1], cells[:, 1:])):
        for i, j in zip(a[a != b].tolist(), b[a != b].tolist()):
            if i and j:
                neighbours[i].add(j)
                neighbours[j].add(i)
    edge = set(np.concatenate([cells[0], cells[-1], cells[:, 0], cells[:, -1]]).tolist())
    pixel_area = pixel_size_um[0] * pixel_size_um[1]
    table = [
        {
            "label": i,
            "nucleus_area_um2": float((nuclei == i).sum() * pixel_area),
            "cell_area_um2": float((cells == i).sum() * pixel_area),
            "touches_edge": i in edge,
            "neighbours": sorted(neighbours[i]),
        }
        for i in ids
    ]
    return cells, table
