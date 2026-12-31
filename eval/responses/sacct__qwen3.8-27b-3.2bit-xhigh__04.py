import re

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]

_MB = 1024.0

_MEM_RE = re.compile(r"(\d+(?:\.\d+)?|\.\d+)([KMGT])?", re.IGNORECASE)
_INT_RE = re.compile(r"\d+")
_SECONDS_RE = re.compile(r"\d+(?:\.\d+)?|\.\d+")


def _duration_field(text, allow_fraction=False):
    if allow_fraction:
        if _SECONDS_RE.fullmatch(text):
            return float(text)
    else:
        if _INT_RE.fullmatch(text):
            return int(text)
    return None


def duration_s(text):
    """
    Convert a sacct duration string to seconds.

    Interprets the format as:
        [days-][hours:]minutes:seconds[.fraction]

    Thus, with no days field:
        "01:30"       -> 1 minute 30 seconds
        "02:00:00"    -> 2 hours
        "00:01.500"   -> 1.5 seconds
    """
    if text is None:
        return None

    s = str(text).strip()
    if not s or s.upper() == "UNLIMITED":
        return None

    days = 0
    if "-" in s:
        day_part, time_part = s.split("-", 1)
        day_value = _duration_field(day_part)
        if day_value is None:
            return None
        days = day_value
    else:
        time_part = s

    parts = time_part.split(":")

    if len(parts) == 1:
        minutes = _duration_field(parts[0])
        if minutes is None:
            return None
        hours = 0
        seconds = 0.0
    elif len(parts) == 2:
        minutes = _duration_field(parts[0])
        seconds = _duration_field(parts[1], allow_fraction=True)
        if minutes is None or seconds is None:
            return None
        hours = 0
    elif len(parts) == 3:
        hours = _duration_field(parts[0])
        minutes = _duration_field(parts[1])
        seconds = _duration_field(parts[2], allow_fraction=True)
        if hours is None or minutes is None or seconds is None:
            return None
    else:
        return None

    return float(days * 86400 + hours * 3600 + minutes * 60 + seconds)


def _parse_mem(text):
    """
    Parse a sacct memory value into (memory_in_mb, is_per_cpu).

    Returns (None, False) when the value cannot be parsed.
    Trailing 'n' (per node) is always ignored.
    Trailing 'c' (per CPU) is detected and reported.
    """
    if text is None:
        return None, False

    s = str(text).strip()
    if not s:
        return None, False

    per_cpu = False

    # Remove trailing per-node / per-CPU markers if present.
    # This also handles combinations such as "Gnc" or "GnC".
    while len(s) > 1 and s[-1].lower() in ("n", "c"):
        if s[-1].lower() == "c":
            per_cpu = True
        s = s[:-1].strip()

    m = _MEM_RE.fullmatch(s)
    if not m:
        return None, per_cpu

    value = float(m.group(1))
    unit = m.group(2)

    if unit is None:
        factor_bytes = 1.0
    else:
        unit = unit.upper()
        factor_bytes = {
            "K": 1024.0,
            "M": 1024.0 ** 2,
            "G": 1024.0 ** 3,
            "T": 1024.0 ** 4,
        }[unit]

    mem_mb = value * factor_bytes / (1024.0 * 1024.0)
    return mem_mb, per_cpu


def mem_mb(text):
    """Convert a sacct memory value to megabytes, ignoring per-node/per-CPU markers."""
    value, _ = _parse_mem(text)
    return value


def req_mem_gb(text, alloc_cpus):
    """
    Convert a sacct requested-memory value to gigabytes for the whole job.

    If the original text ends in 'c' (per CPU), the parsed per-CPU value is
    multiplied by alloc_cpus before converting MB to GB.
    """
    mem, per_cpu = _parse_mem(text)
    if mem is None:
        return None

    if per_cpu:
        if alloc_cpus is None:
            return None
        try:
            cpus = int(alloc_cpus)
        except (TypeError, ValueError):
            return None
        mem *= cpus

    return mem / 1024.0
