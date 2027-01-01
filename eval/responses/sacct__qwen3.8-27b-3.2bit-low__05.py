"""Convert text values from Slurm's sacct command into numbers."""


def duration_s(text):
    """Return a duration in seconds as a float.

    The format is [days-][hours:]minutes:seconds[.fraction].
    Returns None if text is None, empty, or a non-numeric word.
    """
    if text is None or text == '':
        return None
    if not any(c.isdigit() for c in text):
        return None

    days = 0
    if '-' in text:
        days_str, text = text.split('-', 1)
        days = int(days_str)

    parts = text.split(':')

    if len(parts) == 1:
        return float(days * 86400 + float(parts[0]))
    elif len(parts) == 2:
        return float(days * 86400 + int(parts[0]) * 60 + float(parts[1]))
    elif len(parts) == 3:
        return float(days * 86400 + int(parts[0]) * 3600
                     + int(parts[1]) * 60 + float(parts[2]))
    else:
        return None


def mem_mb(text):
    """Return a memory amount in MB as a float.

    Values may end in K, M, G, or T (powers of 1024);
    a value with no unit is in bytes.
    A trailing 'n' (per node) or 'c' (per CPU) is ignored.
    Returns None if text is None or empty.
    """
    if text is None or text == '':
        return None

    # Strip a trailing per-node / per-CPU suffix
    if text[-1] in ('n', 'c'):
        text = text[:-1]

    if not text:
        return None

    unit_to_mb = {
        'K': 1.0 / 1024.0,
        'M': 1.0,
        'G': 1024.0,
        'T': 1024.0 * 1024.0,
    }

    if text[-1].upper() in unit_to_mb:
        number = float(text[:-1])
        return number * unit_to_mb[text[-1].upper()]
    else:
        # No unit: the value is in bytes
        return float(text) / (1024.0 * 1024.0)


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB (1024 MB) as a float.

    If text ends in 'c', the per-CPU amount is multiplied by alloc_cpus.
    Returns None if text is None or empty.
    """
    if text is None or text == '':
        return None

    multiplier = 1
    if text.endswith('c'):
        multiplier = alloc_cpus
        text = text[:-1]

    mb = mem_mb(text)
    if mb is None:
        return None
    return (mb * multiplier) / 1024.0
