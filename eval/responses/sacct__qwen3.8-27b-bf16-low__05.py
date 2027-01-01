"""Convert text values from Slurm's ``sacct`` command into numbers.

Only the Python standard library is used.
"""

import re

# [days-][hours:]minutes:seconds[.fraction]
_DURATION_RE = re.compile(
    r'^(?:(\d+)-)?(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)$'
)

# number + optional size unit (K/M/G/T) + optional per-node/per-cpu suffix (n/c)
_MEM_RE = re.compile(
    r'^(\d+(?:\.\d+)?)([KMGTC]?)([nc]?)$'
)

_MB_MULTIPLIERS = {
    '': 1.0 / (1024 * 1024),   # bytes → MB
    'K': 1.0 / 1024,           # KiB  → MB
    'M': 1.0,                  # MiB  → MB
    'G': 1024.0,               # GiB  → MB
    'T': 1024.0 * 1024,        # TiB  → MB
}


def duration_s(text):
    """Return *text* as a duration in seconds (float), or *None*.

    Accepted format: ``[days-][hours:]minutes:seconds[.fraction]``

    Examples::

        >>> duration_s('01:30')
        90.0
        >>> duration_s('02:00:00')
        7200.0
        >>> duration_s('1-02:03:04')
        93784.0
        >>> duration_s('00:01.500')
        1.5
        >>> duration_s('UNLIMITED')
        >>> duration_s(None)
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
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
    """Return *text* as a memory amount in MB (float), or *None*.

    The value may carry a size suffix (``K``, ``M``, ``G``, ``T``;
    multiples of 1024).  A value with no size suffix is interpreted as
    bytes.  A trailing ``n`` (per node) or ``c`` (per CPU) suffix that
    older Slurm versions emit is ignored.

    Examples::

        >>> mem_mb('728064K')
        711.0
        >>> mem_mb('2.5G')
        2560.0
        >>> mem_mb('4Gn')
        4096.0
        >>> mem_mb('4000Mc')
        4000.0
        >>> mem_mb(None)
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None
    m = _MEM_RE.match(text)
    if m is None:
        return None
    value = float(m.group(1))
    unit = m.group(2)
    # group(3) (per-node / per-cpu suffix) is intentionally ignored
    return value * _MB_MULTIPLIERS[unit]


def req_mem_gb(text, alloc_cpus):
    """Return the whole-job memory request in GB (float), or *None*.

    *text* uses the same format as accepted by :func:`mem_mb`.
    If it ends in ``c`` (per CPU) the value is multiplied by
    *alloc_cpus* (an int).  The result is expressed in GiB.

    Examples::

        >>> req_mem_gb('4Gc', 32)
        128.0
        >>> req_mem_gb('4Gn', 32)
        4.0
        >>> req_mem_gb('2G', 16)
        2.0
        >>> req_mem_gb(None, 16)
    """
    if text is None:
        return None
    text = text.strip()
    if not text:
        return None
    m = _MEM_RE.match(text)
    if m is None:
        return None
    value = float(m.group(1))
    unit = m.group(2)
    suffix = m.group(3)
    mb = value * _MB_MULTIPLIERS[unit]
    if suffix == 'c':
        mb *= alloc_cpus
    return mb / 1024.0
