"""Convert text values from Slurm's sacct command into numbers."""


def duration_s(text):
    """Return a duration in seconds as a float, or None."""
    if text is None:
        return None
    text = text.strip()
    if text == '' or text == 'UNLIMITED':
        return None

    days = 0
    if '-' in text:
        days_str, text = text.split('-', 1)
        days = int(days_str)

    parts = text.split(':')
    hours = 0
    minutes = 0
    seconds = 0.0

    if len(parts) == 2:
        minutes = int(parts[0])
        seconds = float(parts[1])
    elif len(parts) == 3:
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])

    total = days * 86400 + hours * 3600 + minutes * 60 + seconds
    return float(total)


def mem_mb(text):
    """Return a memory amount in MB as a float, or None."""
    if text is None:
        return None
    text = text.strip()
    if text == '':
        return None

    # Strip trailing 'n' (per node) or 'c' (per CPU)
    if text[-1] in ('n', 'c'):
        text = text[:-1]

    # Determine unit suffix
    unit = ''
    if text and text[-1] in ('K', 'M', 'G', 'T'):
        unit = text[-1]
        text = text[:-1]

    value = float(text)

    if unit == 'K':
        result = value / 1024.0
    elif unit == 'M':
        result = value
    elif unit == 'G':
        result = value * 1024.0
    elif unit == 'T':
        result = value * 1024.0 * 1024.0
    else:
        # No unit: value is in bytes
        result = value / (1024.0 * 1024.0)

    return result


def req_mem_gb(text, alloc_cpus):
    """Return the job's requested memory in GB (1024 MB) as a float, or None."""
    if text is None:
        return None
    text = text.strip()
    if text == '':
        return None

    per_cpu = text[-1] == 'c'

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024.0
