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

    # Skip a non-numeric first row instead of giving it to pandas as a header.
    # Using header=0 can make pandas drop leading data columns as an index when
    # the header row has a different number of fields than the data rows.
    skiprows = 0 if _is_numeric_row(first_line) else 1

    return pd.read_csv(
        csv_path,
        header=None,
        skiprows=skiprows,
        index_col=None,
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
