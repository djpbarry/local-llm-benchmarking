import re

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]

_DURATION_RE = re.compile(
    r"(?:(?P<days>\d+)-)?"
    r"(?:(?P<hours>\d+):)?"
    r"(?P<minutes>\d+):"
    r"(?P<seconds>\d+(?:\.\d+)?)"
)

_MEM_RE = re.compile(
    r"(?P<value>(?:\d+\.?\d*|\.\d+))(?P<unit>[KMGT])?",
    re.IGNORECASE,
)

_MEM_FACTORS = {
    "K": 1024,
    "M": 1024 ** 2,
    "G": 1024 ** 3,
    "T": 1024 ** 4,
}


def _parse_mem_bytes(text):
    """Parse a Slurm memory value into bytes, returning None if unparseable."""
    if text is None:
        return None

    text = str(text).strip()
    if not text:
        return None

    # Older Slurm versions may append per-node (n) or per-CPU (c) suffixes.
    while text and text[-1] in "ncNC":
        text = text[:-1]

    if not text:
        return None

    match = _MEM_RE.fullmatch(text)
    if match is None:
        return None

    value = float(match.group("value"))
    unit = match.group("unit")
    factor = _MEM_FACTORS.get(unit.upper(), 1) if unit else 1

    return value * factor


def duration_s(text):
    """
    Convert a Slurm elapsed-time string to seconds.

    Supported format: [days-][hours:]minutes:seconds[.fraction]
    Returns None for None, empty strings, or non-numeric values such as
    UNLIMITED.
    """
    if text is None:
        return None

    text = str(text).strip()
    if not text:
        return None

    # Reject words such as UNLIMITED, N/A, NONE, etc.
    if not any(ch.isdigit() for ch in text):
        return None

    match = _DURATION_RE.fullmatch(text)
    if match is None:
        return None

    days = int(match.group("days") or 0)
    hours = int(match.group("hours") or 0)
    minutes = int(match.group("minutes"))
    seconds = float(match.group("seconds"))

    return float(days * 86400 + hours * 3600 + minutes * 60 + seconds)


def mem_mb(text):
    """
    Convert a Slurm memory string to megabytes.

    Units are K, M, G, or T (powers of 1024). A value with no unit is bytes.
    Trailing per-node/per-CPU suffixes n/c are ignored.
    Returns None for None or empty input.
    """
    bytes_value = _parse_mem_bytes(text)
    if bytes_value is None:
        return None

    return bytes_value / (1024.0 * 1024.0)


def req_mem_gb(text, alloc_cpus):
    """
    Convert a Slurm requested-memory string to gigabytes for the whole job.

    If the value ends in c (per CPU), it is multiplied by alloc_cpus.
    Values ending in n (per node) are treated as whole-job values here.
    Returns None for None or empty input.
    """
    if text is None:
        return None

    s = str(text).strip()
    if not s:
        return None

    multiply_by_cpus = s.lower().endswith("c")

    bytes_value = _parse_mem_bytes(s)
    if bytes_value is None:
        return None

    mb = bytes_value / (1024.0 * 1024.0)

    if multiply_by_cpus:
        if alloc_cpus is None:
            return None
        mb *= alloc_cpus

    return mb / 1024.0
