"""Convert Slurm ``sacct`` text values into numbers.

Uses only the standard library.
"""

import re

# [days-][hours:]minutes:seconds[.fraction]
_DURATION_RE = re.compile(
    r'^(?:(\d+)-)?'       # optional days-
    r'(?:(\d+):)?'        # optional hours:
    r'(\d+):'             # minutes:
    r'(\d+(?:\.\d+)?)$'   # seconds[.fraction]
)

# number [unit] [per-node/per-CPU suffix]
_MEM_RE = re.compile(
    r'^(\d+(?:\.\d+)?)'   # numeric part
    r'([KMGT])?'          # optional size unit
    r'([nc])?$'           # optional per-node / per-CPU suffix
)

_BYTE_FACTORS = {
    None: 1,
    'K': 1024,
    'M': 1024 ** 2,
    'G': 1024 ** 3,
    'T': 1024 ** 4,
}


def duration_s(text):
    """Return *text* (a ``sacct`` duration string) as seconds (float).

    Accepted format: ``[days-][hours:]minutes:seconds[.fraction]``
    Returns ``None`` for ``None``, empty string, or non-matching text
    (e.g. ``"UNLIMITED"``).
    """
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
    """Return *text* (a ``sacct`` memory string) as MB (float).

    The value may end in ``K``, ``M``, ``G``, or ``T`` (powers of 1024).
    A bare number is in bytes.  A trailing ``n`` (per-node) or ``c``
    (per-CPU) suffix is ignored.
    Returns ``None`` for ``None`` or an empty string.
    """
    if text is None or text == '':
        return None
    m = _MEM_RE.match(text)
    if m is None:
        return None
    value = float(m.group(1))
    byte_factor = _BYTE_FACTORS[m.group(2)]
    return value * byte_factor / (1024 ** 2)


def req_mem_gb(text, alloc_cpus):
    """Return the job-wide memory request in GB (float).

    *text* uses the same format as :func:`mem_mb`.  If the value carries
    a ``c`` (per-CPU) suffix it is multiplied by *alloc_cpus* (int).
    A trailing ``n`` (per-node) is **not** multiplied.
    Returns ``None`` for ``None`` or an empty string.
    """
    if text is None or text == '':
        return None
    per_cpu = text[-1] == 'c'
    mb = mem_mb(text)
    if mb is None:
        return None
    if per_cpu:
        mb *= alloc_cpus
    return mb / 1024
