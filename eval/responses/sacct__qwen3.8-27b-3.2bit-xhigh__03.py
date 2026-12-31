"""Convert textual Slurm `sacct` values into numbers."""

import re

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]

_DURATION_RE = re.compile(
    r"^(?:(?P<days>\d+)-)?(?:(?P<hours>\d+):)?(?P<minutes>\d+):(?P<seconds>\d+(?:\.\d+)?)$"
)

_MEM_RE = re.compile(
    r"^\s*(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>[KMGTP]?)\s*(?P<suffix>[nc]?)\s*$",
    re.IGNORECASE,
)

_MEM_TO_MB = {
    "": 1.0 / (1024.0 * 1024.0),
    "K": 1.0 / 1024.0,
    "M": 1.0,
    "G": 1024.0,
    "T": 1024.0 * 1024.0,
}


def duration_s(text):
    """Return a Slurm duration string as a float number of seconds, or None."""
    if text is None:
        return None

    value = str(text).strip()
    if not value or value.upper() == "UNLIMITED":
        return None

    match = _DURATION_RE.match(value)
    if match is None:
        return None

    total = 0.0
    if match.group("days"):
        total += int(match.group("days")) * 86400.0
    if match.group("hours"):
        total += int(match.group("hours")) * 3600.0

    total += float(match.group("minutes")) * 60.0
    total += float(match.group("seconds"))
    return total


def mem_mb(text):
    """Return a Slurm memory string as a float number of MB, or None."""
    if text is None:
        return None

    value = str(text).strip()
    if not value:
        return None

    match = _MEM_RE.match(value)
    if match is None:
        return None

    amount = float(match.group("value"))
    unit = match.group("unit").upper()
    return amount * _MEM_TO_MB[unit]


def req_mem_gb(text, alloc_cpus):
    """Return a whole-job memory request in GB, or None."""
    if text is None:
        return None

    value = str(text).strip()
    if not value:
        return None

    mb = mem_mb(text)
    if mb is None:
        return None

    if value.casefold().endswith("c"):
        if alloc_cpus is None:
            return None
        try:
            cpus = int(alloc_cpus)
        except (TypeError, ValueError):
            return None
        mb *= cpus

    return mb / 1024.0
