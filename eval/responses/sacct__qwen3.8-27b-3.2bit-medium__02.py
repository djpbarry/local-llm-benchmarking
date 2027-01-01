"""Convert Slurm sacct text values into numbers."""

import re

_DURATION_RE = re.compile(
    r'^(?:(\d+)-)?'        # optional days-
    r'(?:(\d+):)?'         # optional hours:
    r'(\d+):'              # minutes:
    r'(\d+(?:\.\d+)?)$'   # seconds[.fraction]
)


def duration_s(text):
    """Return a duration in seconds as a float, or None."""
    if text is None or text == '':
        return None
    m = _DURATION_RE.match(text)
    if m is None:
        return None
    days = int(m.group(1)) if m.group(1) else 0
    hours = int(m.group(2)) if m.group(2) else 0
    minutes = int(m.group(3))
    seconds = float(m.group(4))
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def mem_mb(text):
    """Return a memory amount in MB as a float, or None."""
    if text is None or text == '':
        return None
    s = text
    # Strip trailing 'n' (per node) or 'c' (per CPU)
    if s[-1] in ('n', 'c'):
        s = s[:-1]
    # Determine the unit suffix
    unit = None
    if s[-1] in ('K', 'M', 'G', 'T'):
        unit = s[-1]
        s = s[:-1]
    try:
        value = float(s)
    except ValueError:
        return None
    if unit is None:       # bytes
        return value / (1024 * 1024)
    elif unit == 'K':
        return value / 1024
    elif unit == 'M':
        return value
    elif unit == 'G':
        return value * 1024
    else:                  # 'T'
        return value * 1024 * 1024


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB (1024 MB), as a float, or None."""
    if text is None or text == '':
        return None
    ends_in_c = text[-1] == 'c'
    mb = mem_mb(text)
    if mb is None:
        return None
    if ends_in_c:
        mb *= alloc_cpus
    return mb / 1024
