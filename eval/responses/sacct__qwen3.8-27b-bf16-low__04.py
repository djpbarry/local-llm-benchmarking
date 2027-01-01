"""Convert text values from Slurm's sacct command into numbers."""

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]


def duration_s(text):
    """Return a duration in seconds as a float.

    Expected format: [days-][hours:]minutes:seconds[.fraction]
    Examples: '01:30', '02:00:00', '1-02:03:04', '00:01.500'

    Returns None if *text* is None, empty, or a non-numeric word
    such as 'UNLIMITED'.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    try:
        days = 0
        if "-" in text:
            days_part, rest = text.split("-", 1)
            days = int(days_part)
        else:
            rest = text

        parts = rest.split(":")
        if len(parts) == 3:
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = float(parts[2])
        elif len(parts) == 2:
            hours = 0
            minutes = int(parts[0])
            seconds = float(parts[1])
        else:
            return None

        return days * 86400 + hours * 3600 + minutes * 60 + seconds
    except (ValueError, IndexError):
        return None


def mem_mb(text):
    """Return a memory amount in MB as a float.

    The value may carry a unit suffix of K, M, G, or T (powers of 1024).
    A trailing 'n' (per node) or 'c' (per CPU) is silently ignored.
    A value with no unit suffix is interpreted as bytes.

    Returns None if *text* is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    try:
        # Strip a trailing per-node / per-CPU marker.
        s = text
        if s[-1] in ("n", "c", "N", "C"):
            s = s[:-1]

        # Detect and remove the unit suffix (if any).
        unit = None
        if s and s[-1] in ("K", "M", "G", "T", "k", "m", "g", "t"):
            unit = s[-1].upper()
            s = s[:-1]

        value = float(s)

        if unit is None:
            # Bare number means bytes.
            return value / (1024.0 * 1024.0)

        multipliers = {
            "K": 1.0 / 1024.0,        # KiB → MiB
            "M": 1.0,                 # MiB → MiB
            "G": 1024.0,              # GiB → MiB
            "T": 1024.0 * 1024.0,     # TiB → MiB
        }
        return value * multipliers[unit]
    except (ValueError, IndexError):
        return None


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for an entire job in GB as a float.

    *text* uses the same format as :func:`mem_mb`.  If it ends with
    'c' (per-CPU), the per-CPU value is multiplied by *alloc_cpus*
    before converting to GB.

    Returns None if *text* is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    per_cpu = text[-1] in ("c", "C")

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024.0
