import numpy as np
from scipy.spatial import Delaunay


def delaunay_edges(coords, max_edge_distance):
    """Return the unique Delaunay edges of ``coords`` no longer than ``max_edge_distance``.

    ``max_edge_distance`` is in the same units as ``coords``. Each edge appears
    once as ``(a, b)`` with ``a < b``; an edge is shared by two triangles, so
    without sorting it would be counted twice.
    """
    n = len(coords)

    if n <= 1:
        return np.empty((0, 2), dtype=int)

    if n == 2:
        d = np.linalg.norm(coords[0] - coords[1])
        if d <= max_edge_distance:
            return np.array([[0, 1]], dtype=int)
        return np.empty((0, 2), dtype=int)

    try:
        simplices = Delaunay(coords).simplices
    except Exception:
        # Degenerate case: all points are collinear, so Qhull cannot produce
        # a valid triangulation.  Link each point to its neighbour along the line.
        direction = coords[1] - coords[0]
        projections = (coords - coords[0]) @ direction / np.linalg.norm(direction)
        order = np.argsort(projections)
        pairs = np.stack([order[:-1], order[1:]], axis=1)
        pairs = np.sort(pairs, axis=1)
        lengths = np.linalg.norm(coords[pairs[:, 0]] - coords[pairs[:, 1]], axis=1)
        return pairs[lengths <= max_edge_distance]

    if len(simplices) == 0:
        return np.empty((0, 2), dtype=int)

    pairs = np.vstack([simplices[:, [0, 1]], simplices[:, [1, 2]], simplices[:, [0, 2]]])
    pairs = np.unique(np.sort(pairs, axis=1), axis=0)
    lengths = np.linalg.norm(coords[pairs[:, 0]] - coords[pairs[:, 1]], axis=1)
    return pairs[lengths <= max_edge_distance]
