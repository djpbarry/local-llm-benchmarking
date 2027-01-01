"""Convert Slurm sacct text values into numbers."""

import re

_DURATION_RE = re.compile(
    r'^(?:(\d+)-)?(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)$'
)


def duration_s(text):
    """Return a duration in seconds as a float.

    Format: [days-][hours:]minutes:seconds[.fraction]
    Returns None if text is None, empty, or a non-numeric word (e.g. UNLIMITED).
    """
    if text is None or text == '':
        return None

    m = _DURATION_RE.match(text)
    if m is None:
        return None

    days = int(m.group(1)) if m.group(1) is not None else 0
    hours = int(m.group(2)) if m.group(2) is not None else 0
    minutes = int(m.group(3))
    seconds = float(m.group(4))

    return days * 86400 + hours * 3600 + minutes * 60 + seconds


_MEM_UNIT_FACTOR = {
    'K': 1 / 1024,       # KB  -> MB
    'M': 1,              # MB  -> MB
    'G': 1024,           # GB  -> MB
    'T': 1024 * 1024,    # TB  -> MB
}


def _parse_mem_value(text):
    """Parse a memory string, returning the numeric value and the unit letter (or None)."""
    # Strip per-node / per-cpu suffix
    if text and text[-1] in ('n', 'c'):
        text = text[:-1]
    if not text:
        return None

    unit = None
    if text[-1] in ('K', 'M', 'G', 'T', 'k', 'm', 'g', 't'):
        unit = text[-1].upper()
        text = text[:-1]

    try:
        value = float(text)
    except ValueError:
        return None

    return value, unit


def mem_mb(text):
    """Return a memory amount in MB as a float.

    Suffixes K, M, G, T are powers of 1024. No suffix means bytes.
    Trailing 'n' (per node) or 'c' (per CPU) is ignored.
    Returns None if text is None or empty.
    """
    if text is None or text == '':
        return None

    parsed = _parse_mem_value(text)
    if parsed is None:
        return None

    value, unit = parsed
    if unit is not None:
        return value * _MEM_UNIT_FACTOR[unit]
    # No unit: value is in bytes
    return value / (1024 * 1024)


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB as a float.

    If text ends in 'c' (per CPU), the per-CPU value is multiplied by alloc_cpus.
    Returns None if text is None or empty.
    """
    if text is None or text == '':
        return None

    per_cpu = text.endswith('c')
    if per_cpu:
        text = text[:-1]

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024
