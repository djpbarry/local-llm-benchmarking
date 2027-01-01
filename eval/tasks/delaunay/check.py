import numpy as np
from scipy.spatial import Delaunay


def same(solution, coords, limit, want):
    coords = np.array(coords, dtype=float).reshape(-1, 2)
    got = np.asarray(solution.delaunay_edges(coords.copy(), limit))
    assert got.ndim == 2 and got.shape[1] == 2, f"{len(coords)} points gave shape {got.shape}"
    assert np.issubdtype(got.dtype, np.integer), f"{len(coords)} points gave {got.dtype}, not integers"
    pairs = [tuple(int(i) for i in row) for row in got]
    assert all(a < b for a, b in pairs), f"not all a < b: {pairs[:10]}"
    assert sorted(pairs) == sorted(want), f"{len(coords)} points gave {pairs[:10]}, not {want[:10]}"


def along_line(solution, start, step, limit=np.inf):
    """Points at uneven gaps along a line, listed out of order."""
    places = [7, 0, 3, 12, 1, 20]
    coords = [(start[0] + p * step[0], start[1] + p * step[1]) for p in places]
    length = np.hypot(*step)
    order = sorted(range(len(places)), key=places.__getitem__)
    want = [
        (min(a, b), max(a, b)) for a, b in zip(order, order[1:])
        if (places[b] - places[a]) * length <= limit
    ]
    same(solution, coords, limit, want)


def check_triangle(solution):
    same(solution, [(0, 0), (4, 0), (0, 3)], np.inf, [(0, 1), (0, 2), (1, 2)])
    same(solution, [(0, 0), (4, 0), (0, 3)], 4.5, [(0, 1), (0, 2)])


def check_many_cells(solution):
    coords = np.random.default_rng(1).uniform(0, 1000, (300, 2))
    for limit in (np.inf, 60):
        want = set()
        for triangle in Delaunay(coords).simplices:
            a, b, c = sorted(int(i) for i in triangle)
            for i, j in ((a, b), (b, c), (a, c)):
                if np.linalg.norm(coords[i] - coords[j]) <= limit:
                    want.add((i, j))
        same(solution, coords, limit, sorted(want))


def check_no_cells(solution):
    same(solution, [], np.inf, [])


def check_one_cell(solution):
    same(solution, [(5, 5)], np.inf, [])


def check_two_cells(solution):
    same(solution, [(5, 5), (1, 2)], np.inf, [(0, 1)])
    same(solution, [(5, 5), (1, 2)], 4, [])


def check_horizontal_line(solution):
    along_line(solution, (10, 50), (2, 0))


def check_vertical_line(solution):
    along_line(solution, (10, 50), (0, 2))


def check_sloping_lines(solution):
    along_line(solution, (0, 0), (1, 1))
    along_line(solution, (10, 50), (3, -2))


def check_sloping_line_with_rounding(solution):
    along_line(solution, (0.1, 0.7), (0.1, 0.3))
    along_line(solution, (1234.56, 789.01), (-0.37, 1.13))


def check_line_with_limit(solution):
    along_line(solution, (10, 50), (0, 2), limit=9)
    along_line(solution, (10, 50), (3, 4), limit=21)


def check_line_with_one_cell_off_it(solution):
    same(
        solution, [(0, 0), (10, 0), (20, 0), (10, 8)], np.inf,
        [(0, 1), (0, 3), (1, 2), (1, 3), (2, 3)],
    )
