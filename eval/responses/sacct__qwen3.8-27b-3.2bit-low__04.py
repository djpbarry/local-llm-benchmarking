"""Convert Slurm `sacct` output values to numbers."""


def duration_s(text):
    """Return a duration in seconds as a float.

    Accepted format: [days-][hours:]minutes:seconds[.fraction]
    Returns None if text is None, empty, or 'UNLIMITED'.
    """
    if text is None or text == '' or text == 'UNLIMITED':
        return None

    days = 0
    if '-' in text:
        days_str, text = text.split('-', 1)
        days = int(days_str)

    parts = text.split(':')
    if len(parts) == 2:
        hours = 0
        minutes = int(parts[0])
        seconds_str = parts[1]
    elif len(parts) == 3:
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds_str = parts[2]
    else:
        return None

    seconds = float(seconds_str)
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def mem_mb(text):
    """Return a memory amount in MB as a float.

    Units: K, M, G, T (powers of 1024). No unit means bytes.
    Trailing 'n' (per node) or 'c' (per CPU) are ignored.
    Returns None if text is None or empty.
    """
    if text is None or text == '':
        return None

    t = text

    # Strip trailing per-node / per-CPU suffix
    if len(t) > 1 and t[-1] in ('n', 'c'):
        t = t[:-1]

    byte_values = {
        'K': 1024,
        'M': 1024 * 1024,
        'G': 1024 * 1024 * 1024,
        'T': 1024 * 1024 * 1024 * 1024,
    }

    unit_bytes = 1  # default: value is in bytes
    if t and t[-1] in byte_values:
        unit_bytes = byte_values[t[-1]]
        t = t[:-1]

    value = float(t)
    return value * unit_bytes / (1024 * 1024)


def req_mem_gb(text, alloc_cpus):
    """Return memory requested for a whole job in GB as a float.

    If text ends in 'c', the per-CPU value is multiplied by alloc_cpus.
    Returns None if text is None or empty.
    """
    if text is None or text == '':
        return None

    per_cpu = len(text) > 1 and text[-1] == 'c'

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024.0
