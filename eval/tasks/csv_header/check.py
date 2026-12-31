import tempfile
from pathlib import Path

ROWS = [
    "1,1,19.79858,6.87695,19.798711,6.876459",
    "2,1,20.69858,6.87695,20.698702,6.876461",
    "3,1,21.59858,-7.77695,21.598699,-7.776470",
]
WANT = [(19798.58, -6876.95), (20698.58, -6876.95), (21598.58, 7776.95)]


def same(solution, header):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "tilePositions.csv"
        path.write_text("\n".join(([header] if header else []) + ROWS) + "\n")
        positions = solution.load_positions(path)
    assert len(positions) == 3, f"{len(positions)} tiles, not 3"
    for tile, (x, y) in enumerate(WANT, start=1):
        got = solution.get_stage_position(positions, tile, 2, 5, 1.5)
        close = all(abs(a - b) < 1e-3 for a, b in zip(got, (x, y, 15.0), strict=True))
        assert close, f"tile {tile} gave {got}, not {(x, y, 15.0)}"


def check_no_header(solution):
    same(solution, None)


def check_short_header(solution):
    same(solution, ",".join(f"positionArray_{i}" for i in range(1, 5)))


def check_full_header(solution):
    same(solution, ",".join(f"positionArray_{i}" for i in range(1, 7)))


def check_quoted_header(solution):
    same(solution, ",".join(f'"positionArray_{i}"' for i in range(1, 5)))


def check_other_names(solution):
    same(solution, "index,section,x,y,x_actual")
