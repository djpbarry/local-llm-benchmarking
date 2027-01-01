import numpy as np
from scipy.spatial import Delaunay


def delaunay_edges(coords, max_edge_distance):
    """Return the unique Delaunay edges of ``coords`` no longer than ``max_edge_distance``.

    ``max_edge_distance`` is in the same units as ``coords``. Each edge appears
    once as ``(a, b)`` with ``a < b``; an edge is shared by two triangles, so
    without sorting it would be counted twice.
    """
    coords = np.asarray(coords)
    n = len(coords)

    if n <= 1:
        return np.empty((0, 2), dtype=int)

    if n == 2:
        dist = np.linalg.norm(coords[0] - coords[1])
        if dist <= max_edge_distance:
            return np.array([[0, 1]], dtype=int)
        return np.empty((0, 2), dtype=int)

    # Detect whether all points are collinear
    v0 = coords[1] - coords[0]
    vecs = coords[1:] - coords[0]
    cross = vecs[:, 0] * v0[1] - vecs[:, 1] * v0[0]

    if np.allclose(cross, 0):
        # All points lie on a line: sort along it and link consecutive points
        t = coords @ v0
        order = np.argsort(t)
        pairs = np.stack([order[:-1], order[1:]], axis=1)
        pairs = np.sort(pairs, axis=1)
        lengths = np.linalg.norm(coords[pairs[:, 0]] - coords[pairs[:, 1]], axis=1)
        return pairs[lengths <= max_edge_distance].astype(int)

    # General (non-degenerate) case
    simplices = Delaunay(coords).simplices
    pairs = np.vstack([simplices[:, [0, 1]], simplices[:, [1, 2]], simplices[:, [0, 2]]])
    pairs = np.unique(np.sort(pairs, axis=1), axis=0)
    lengths = np.linalg.norm(coords[pairs[:, 0]] - coords[pairs[:, 1]], axis=1)
    return pairs[lengths <= max_edge_distance]
