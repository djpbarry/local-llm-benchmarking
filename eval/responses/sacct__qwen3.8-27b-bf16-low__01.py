"""Convert text values from Slurm's sacct command into numbers."""


def duration_s(text):
    """Return a duration in seconds as a float.

    The format is [days-][hours:]minutes:seconds[.fraction].
    Returns None if text is None, empty, or a non-numeric word.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    # Reject non-numeric words like UNLIMITED, Infinity, etc.
    if not any(ch.isdigit() for ch in text):
        return None

    try:
        # Handle optional days prefix
        days = 0
        if '-' in text:
            days_part, text = text.split('-', 1)
            days = int(days_part)

        # Parse [hours:]minutes:seconds[.fraction]
        parts = text.split(':')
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


def _parse_mem(text):
    """Internal helper: parse a memory string.

    Returns (mb_value, has_c_suffix) or (None, False) on failure.
    """
    text = text.strip()
    if not text:
        return None, False

    # Strip per-node (n) or per-CPU (c) suffix
    has_c = False
    if text[-1] in ('n', 'c'):
        has_c = (text[-1] == 'c')
        text = text[:-1]

    # Multipliers to convert the numeric value directly to MB
    to_mb = {
        'K': 1.0 / 1024,
        'M': 1.0,
        'G': 1024.0,
        'T': 1024.0 * 1024.0,
    }

    # Detect and strip unit
    unit = None
    if text and text[-1] in to_mb:
        unit = text[-1]
        text = text[:-1]

    try:
        value = float(text)
    except (ValueError, TypeError):
        return None, False

    if unit is None:
        # No unit means bytes
        mb = value / (1024.0 * 1024.0)
    else:
        mb = value * to_mb[unit]

    return mb, has_c


def mem_mb(text):
    """Return a memory amount in MB as a float.

    The value may end in K, M, G, T (powers of 1024) optionally
    followed by n (per node) or c (per CPU), which are ignored.
    A value with no unit is in bytes.
    Returns None if text is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    mb, _ = _parse_mem(text)
    return mb


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB as a float.

    If text ends in 'c', the per-CPU value is multiplied by alloc_cpus.
    Returns None if text is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    mb, has_c = _parse_mem(text)
    if mb is None:
        return None

    if has_c:
        mb *= alloc_cpus

    return mb / 1024.0
