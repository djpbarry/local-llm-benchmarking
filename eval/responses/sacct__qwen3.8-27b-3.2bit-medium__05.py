"""Convert Slurm `sacct` text values into numeric values.

Uses only the standard library.
"""

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]


def duration_s(text):
    """Return a Slurm duration string as seconds (float).

    Accepted format: [days-][hours:]minutes:seconds[.fraction]
    Examples: '01:30', '02:00:00', '1-02:03:04', '00:01.500'

    Returns None if *text* is None, empty, or a non-numeric token
    such as 'UNLIMITED'.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    days = 0
    rest = text

    # Split off optional "days-" prefix
    if "-" in rest:
        dash_parts = rest.split("-", 1)
        if not dash_parts[0].isdigit():
            return None
        days = int(dash_parts[0])
        rest = dash_parts[1]

    colon_parts = rest.split(":")

    try:
        if len(colon_parts) == 3:
            # hours:minutes:seconds[.fraction]
            hours = int(colon_parts[0])
            minutes = int(colon_parts[1])
            seconds = float(colon_parts[2])
        elif len(colon_parts) == 2:
            # minutes:seconds[.fraction]
            hours = 0
            minutes = int(colon_parts[0])
            seconds = float(colon_parts[1])
        else:
            return None
    except (ValueError, IndexError):
        return None

    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def mem_mb(text):
    """Return a Slurm memory string as megabytes (float).

    Units (powers of 1024): K, M, G, T.  No unit means bytes.
    Trailing 'n' (per-node) or 'c' (per-CPU) suffixes are ignored.

    Returns None if *text* is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    # Strip trailing per-node / per-CPU marker
    if text[-1] in ("n", "c"):
        text = text[:-1]

    # Identify the unit suffix
    multipliers = {
        "K": 1024,
        "M": 1024 ** 2,
        "G": 1024 ** 3,
        "T": 1024 ** 4,
    }

    multiplier = 1  # default: bytes
    if text and text[-1] in multipliers:
        multiplier = multipliers[text[-1]]
        text = text[:-1]

    try:
        value = float(text)
    except ValueError:
        return None

    return value * multiplier / (1024 * 1024)


def req_mem_gb(text, alloc_cpus):
    """Return the whole-job memory request in GB (float).

    *text* uses the same format as :func:`mem_mb`.
    If the text ends in 'c' (per-CPU), the per-CPU value is
    multiplied by *alloc_cpus*.  Otherwise no multiplication is
    applied (the value is already per-node or per-job).

    Returns None if *text* is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    per_cpu = text.endswith("c")

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024.0
