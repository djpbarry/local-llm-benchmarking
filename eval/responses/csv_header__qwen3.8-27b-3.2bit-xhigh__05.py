from pathlib import Path

import pandas as pd


def _is_numeric_row(line: str) -> bool:
    try:
        [float(field.strip().strip('"')) for field in line.split(',')]
        return True
    except ValueError:
        return False


def load_positions(csv_path: Path) -> pd.DataFrame:
    """Read tilePositions.csv, with or without a header row.

    Columns are used by position and row N is tile N+1, so a header row is
    skipped, never read as a tile.
    """
    with open(csv_path) as handle:
        first_line = handle.readline()

    # Skip the header row instead of using pandas' header mechanism.
    # header=0 lets the header row shape/align the table, which can be
    # wrong when the header has a different number of columns than data.
    skip_first_row = not _is_numeric_row(first_line)

    return pd.read_csv(
        csv_path,
        header=None,
        skiprows=1 if skip_first_row else 0,
        index_col=False,
    )


def get_stage_position(positions: pd.DataFrame, tile_index: int, z_index: int,
                       num_z_slices: int, pixel_size_z: float):
    row = positions.iloc[tile_index - 1]
    mm_to_um = 1000
    return (
        float(row.iloc[2]) * mm_to_um,
        float(-1 * row.iloc[3]) * mm_to_um,
        float(z_index * num_z_slices * pixel_size_z),
    )
