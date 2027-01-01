"""Convert Slurm sacct text values to numeric values."""


def duration_s(text):
    """Return a duration in seconds (float) parsed from sacct duration text.

    Accepted format: [days-][hours:]minutes:seconds[.fraction]
    Returns None if text is None, empty, or a non-numeric word (e.g. UNLIMITED).
    """
    if text is None or text.strip() == '':
        return None
    text = text.strip()

    # Reject non-numeric words such as UNLIMITED, INF, etc.
    if not any(c.isdigit() for c in text):
        return None

    days = 0
    if '-' in text:
        days_part, rest = text.split('-', 1)
        try:
            days = int(days_part)
        except ValueError:
            return None
        text = rest

    parts = text.split(':')
    try:
        if len(parts) == 2:
            minutes = float(parts[0])
            seconds = float(parts[1])
            return days * 86400 + minutes * 60 + seconds
        elif len(parts) == 3:
            hours = float(parts[0])
            minutes = float(parts[1])
            seconds = float(parts[2])
            return days * 86400 + hours * 3600 + minutes * 60 + seconds
    except ValueError:
        return None

    return None


def mem_mb(text):
    """Return a memory amount in MB (float) parsed from sacct memory text.

    Accepts values ending in K, M, G, T (powers of 1024) or a bare byte count.
    Trailing 'n' (per node) or 'c' (per CPU) suffixes are ignored.
    Returns None if text is None or empty (or unparseable).
    """
    if text is None or text.strip() == '':
        return None
    text = text.strip()

    # Strip per-node / per-CPU suffix
    if text[-1] in ('n', 'c'):
        text = text[:-1]

    if not text:
        return None

    # Factor to convert to MB
    multipliers = {
        'K': 1.0 / 1024,          # KB -> MB
        'M': 1.0,                 # MB -> MB
        'G': 1024.0,              # GB -> MB
        'T': 1024.0 * 1024,       # TB -> MB
    }

    unit = text[-1]
    if unit in multipliers:
        value_str = text[:-1]
        factor = multipliers[unit]
    else:
        # Bare number is in bytes
        value_str = text
        factor = 1.0 / (1024 * 1024)

    try:
        number = float(value_str)
    except ValueError:
        return None

    return number * factor


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB (1024 MB).

    If *text* ends in 'c' (per-CPU), the value is multiplied by *alloc_cpus*.
    Returns None if text is None or empty (or unparseable).
    """
    if text is None or text.strip() == '':
        return None
    text = text.strip()

    per_cpu = text.endswith('c')

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024.0
