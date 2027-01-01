import numpy as np


def blocks(shape, **boxes):
    """An image of rectangular nuclei: blocks((9, 9), n3=(1, 1, 2, 2)) has label 3 at rows 1-2, columns 1-2."""
    image = np.zeros(shape, dtype=np.int32)
    for name, (top, left, bottom, right) in boxes.items():
        image[top:bottom + 1, left:right + 1] = int(name[1:])
    return image


def grow(solution, nuclei, distance, spacing):
    """Run the solution, check its cells by brute force, and return (cells, table)."""
    before = nuclei.copy()
    cells, table = solution.grow_cells(nuclei, distance, spacing)
    assert np.array_equal(nuclei, before), "the input array was changed"
    cells = np.asarray(cells)
    assert cells.shape == nuclei.shape, f"shape {cells.shape}, not {nuclei.shape}"
    assert np.issubdtype(cells.dtype, np.integer), f"cells are {cells.dtype}, not integers"
    rows, cols = np.indices(nuclei.shape)
    nearest = {}
    for label in (int(i) for i in np.unique(nuclei) if i):
        r, c = np.nonzero(nuclei == label)
        nearest[label] = np.sqrt(
            ((rows[..., None] - r) * spacing[0]) ** 2 + ((cols[..., None] - c) * spacing[1]) ** 2
        ).min(axis=-1)
    for place in np.ndindex(nuclei.shape):
        distances = {label: d[place] for label, d in nearest.items()}
        closest = min(distances.values(), default=np.inf)
        allowed = {k for k, d in distances.items() if d <= closest + 1e-9} if closest <= distance else {0}
        assert int(cells[place]) in allowed, f"pixel {place} is {cells[place]}, not {sorted(allowed)}"
    labels = [row["label"] for row in table]
    assert labels == sorted(nearest), f"table has labels {labels}, not {sorted(nearest)}"
    return cells, {row["label"]: row for row in table}


def column(table, key):
    return {label: row[key] for label, row in table.items()}


def check_one_nucleus(solution):
    _, table = grow(solution, blocks((15, 15), n1=(6, 6, 8, 8)), 2.5, (1.0, 1.0))
    assert abs(table[1]["nucleus_area_um2"] - 9) < 1e-6, table
    assert abs(table[1]["cell_area_um2"] - 45) < 1e-6, table


def check_distance_is_in_micrometres(solution):
    grow(solution, blocks((21, 21), n1=(9, 9, 11, 11)), 2.6, (0.5, 0.5))


def check_pixels_that_are_not_square(solution):
    nuclei = blocks((25, 25), n1=(10, 10, 12, 12), n2=(10, 17, 12, 19))
    for spacing in ((1.0, 0.4), (0.4, 1.0)):
        cells, table = grow(solution, nuclei, 2.1, spacing)
        for label, row in table.items():
            for key, image in (("nucleus_area_um2", nuclei), ("cell_area_um2", cells)):
                want = np.count_nonzero(image == label) * 0.4
                assert abs(row[key] - want) < 1e-6, f"{key} of {label} is {row[key]}, not {want}"


def check_crowded_nuclei_with_gaps_in_labels(solution):
    rng = np.random.default_rng(3)
    nuclei = np.zeros((40, 50), dtype=np.int32)
    for label in (3, 7, 12, 40, 41, 500, 70000):
        r, c = rng.integers(3, 37), rng.integers(3, 47)
        nuclei[r - 2:r + 2, c - 1:c + 3] = label
    grow(solution, nuclei, 6.2, (0.7, 0.9))


def check_neighbours(solution):
    nuclei = blocks((12, 30), n2=(4, 3, 6, 5), n9=(4, 10, 6, 12), n5=(4, 24, 6, 26))
    _, table = grow(solution, nuclei, 2.5, (1.0, 1.0))
    want = {2: [9], 5: [], 9: [2]}
    got = {k: [int(i) for i in v] for k, v in column(table, "neighbours").items()}
    assert got == want, f"neighbours {got}, not {want}"


def check_neighbours_across_rows(solution):
    nuclei = blocks((30, 9), n8=(3, 3, 5, 5), n4=(10, 3, 12, 5), n6=(17, 3, 19, 5))
    _, table = grow(solution, nuclei, 2.5, (1.0, 1.0))
    got = {k: [int(i) for i in v] for k, v in column(table, "neighbours").items()}
    assert got == {4: [6, 8], 6: [4], 8: [4]}, f"neighbours {got}"


def check_corners_do_not_count(solution):
    nuclei = blocks((8, 8), n1=(2, 2, 3, 3), n2=(4, 4, 5, 5))
    _, table = grow(solution, nuclei, 0.5, (1.0, 1.0))
    got = column(table, "neighbours")
    assert all(len(v) == 0 for v in got.values()), f"neighbours {got}, but they only touch at a corner"


def check_edges(solution):
    nuclei = blocks((30, 30), n1=(2, 12, 4, 14), n2=(14, 14, 16, 16), n3=(14, 26, 16, 27), n4=(25, 5, 27, 7),
                    n5=(14, 2, 16, 4))
    _, table = grow(solution, nuclei, 2.0, (1.0, 1.0))
    got = {k: bool(v) for k, v in column(table, "touches_edge").items()}
    want = {1: True, 2: False, 3: True, 4: True, 5: True}
    assert got == want, f"touches_edge {got}, not {want}"


def check_no_nuclei(solution):
    grow(solution, np.zeros((6, 7), dtype=np.int32), 3.0, (1.0, 1.0))


def check_no_growth(solution):
    nuclei = blocks((10, 10), n1=(2, 2, 4, 4), n2=(2, 5, 4, 7))
    cells, table = grow(solution, nuclei, 0, (1.0, 1.0))
    got = {k: [int(i) for i in v] for k, v in column(table, "neighbours").items()}
    assert got == {1: [2], 2: [1]}, f"neighbours {got}"
