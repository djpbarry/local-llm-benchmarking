"""Convert text values from Slurm's sacct command into numbers."""

import re

_DURATION_RE = re.compile(
    r'^(?:(\d+)-)?(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)$'
)

_MEM_RE = re.compile(
    r'^(\d+(?:\.\d+)?)([KMGTC]?)([nc]?)$'
)

_MEM_UNIT_TO_BYTES = {
    '': 1,
    'K': 1024,
    'M': 1024 ** 2,
    'G': 1024 ** 3,
    'T': 1024 ** 4,
}


def duration_s(text):
    """Return a duration in seconds as a float.

    The expected format is ``[days-][hours:]minutes:seconds[.fraction]``.
    Returns ``None`` if *text* is ``None``, empty, or not a valid duration
    (e.g. ``"UNLIMITED"``).
    """
    if text is None or text == '':
        return None
    m = _DURATION_RE.match(text.strip())
    if m is None:
        return None
    days = int(m.group(1)) if m.group(1) else 0
    hours = int(m.group(2)) if m.group(2) else 0
    minutes = int(m.group(3))
    seconds = float(m.group(4))
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def _parse_mem(text):
    """Parse a memory string.

    Returns a tuple ``(value_in_bytes, is_per_cpu)`` or ``(None, False)``
    if the text is not a valid memory value.
    """
    if text is None or text == '':
        return None, False
    m = _MEM_RE.match(text.strip())
    if m is None:
        return None, False
    value = float(m.group(1))
    unit = m.group(2)
    is_per_cpu = (m.group(3) == 'c')
    value_in_bytes = value * _MEM_UNIT_TO_BYTES[unit]
    return value_in_bytes, is_per_cpu


def mem_mb(text):
    """Return a memory amount in MB as a float.

    The value may end in ``K``, ``M``, ``G``, or ``T`` (powers of 1024).
    A value with no unit is interpreted as bytes.  Trailing ``n`` (per
    node) or ``c`` (per CPU) suffixes are ignored.
    Returns ``None`` if *text* is ``None`` or empty.
    """
    value_in_bytes, _ = _parse_mem(text)
    if value_in_bytes is None:
        return None
    return value_in_bytes / (1024 ** 2)


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB as a float.

    *text* uses the same format as for :func:`mem_mb`.  If it ends in
    ``c`` the per-CPU value is multiplied by *alloc_cpus*.
    Returns ``None`` if *text* is ``None`` or empty.
    """
    value_in_bytes, is_per_cpu = _parse_mem(text)
    if value_in_bytes is None:
        return None
    if is_per_cpu:
        value_in_bytes *= alloc_cpus
    return value_in_bytes / (1024 ** 3)
