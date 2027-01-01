"""Convert text values from Slurm's sacct command into numbers."""


def duration_s(text):
    """Return a duration in seconds as a float.

    Format: [days-][hours:]minutes:seconds[.fraction]
    Returns None if text is None, empty, or a non-numeric word like UNLIMITED.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    days = 0
    if '-' in text:
        day_part, _, rest = text.partition('-')
        try:
            days = int(day_part)
        except ValueError:
            return None
        text = rest

    parts = text.split(':')
    try:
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
    except ValueError:
        return None

    return float(days * 86400 + hours * 3600 + minutes * 60 + seconds)


def mem_mb(text):
    """Return an amount of memory in MB as a float.

    Value may end in K, M, G, or T (multiples of 1024).
    A value with no unit is in bytes.  A trailing 'n' or 'c' is ignored.
    Returns None if text is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    if text.endswith('n') or text.endswith('c'):
        text = text[:-1]

    try:
        if text.endswith('K'):
            return float(text[:-1]) / 1024
        elif text.endswith('M'):
            return float(text[:-1])
        elif text.endswith('G'):
            return float(text[:-1]) * 1024
        elif text.endswith('T'):
            return float(text[:-1]) * 1024 * 1024
        else:
            return float(text) / (1024 * 1024)
    except ValueError:
        return None


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB as a float.

    Same format as mem_mb.  If the value ends in 'c' (per CPU),
    the result is multiplied by alloc_cpus.  1 GB = 1024 MB.
    Returns None if text is None or empty.
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None

    per_cpu = False
    if text.endswith('c'):
        per_cpu = True
        text = text[:-1]
    elif text.endswith('n'):
        text = text[:-1]

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024
