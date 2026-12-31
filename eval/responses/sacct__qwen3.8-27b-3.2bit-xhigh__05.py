"""Convert text values from Slurm's sacct command into numbers."""

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]

_SECONDS_PER_DAY = 86400
_SECONDS_PER_HOUR = 3600
_SECONDS_PER_MINUTE = 60

_MEMORY_TO_MB = {
    "k": 1.0 / 1024.0,
    "m": 1.0,
    "g": 1024.0,
    "t": 1024.0 * 1024.0,
}
_BYTES_TO_MB = 1.0 / (1024.0 * 1024.0)


def duration_s(text):
    """Return a Slurm duration as seconds, or None."""
    if text is None:
        return None

    s = str(text).strip()
    if not s:
        return None

    if not any(ch.isdigit() for ch in s):
        return None

    days = 0
    if "-" in s:
        day_part, _, remainder = s.partition("-")
        day_part = day_part.strip()
        remainder = remainder.strip()

        if not day_part.isdigit():
            return None

        days = int(day_part)
        s = remainder

    if ":" not in s:
        try:
            seconds = float(s)
        except ValueError:
            return None

        if seconds < 0:
            return None

        return float(days * _SECONDS_PER_DAY + seconds)

    parts = s.split(":")
    if len(parts) > 3:
        return None

    hours = 0
    minutes = 0
    try:
        if len(parts) == 2:
            minutes = int(parts[0])
            seconds = float(parts[1])
        else:
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds = float(parts[2])
    except ValueError:
        return None

    if hours < 0 or minutes < 0 or seconds < 0:
        return None

    total = days * _SECONDS_PER_DAY
    total += hours * _SECONDS_PER_HOUR
    total += minutes * _SECONDS_PER_MINUTE
    total += seconds

    return float(total)


def mem_mb(text):
    """Return a Slurm memory amount in MB, or None."""
    if text is None:
        return None

    s = str(text).strip().lower()
    if not s:
        return None

    if not any(ch.isdigit() for ch in s):
        return None

    core = s
    while core and core[-1] in "nc":
        core = core[:-1]

    if not core:
        return None

    unit = core[-1]
    number = core[:-1]
    if unit not in _MEMORY_TO_MB:
        unit = None
        number = core

    try:
        value = float(number)
    except ValueError:
        return None

    if value < 0:
        return None

    factor = _MEMORY_TO_MB.get(unit, _BYTES_TO_MB)
    return float(value * factor)


def req_mem_gb(text, alloc_cpus):
    """Return requested job memory in GB, or None."""
    if text is None:
        return None

    s = str(text).strip()
    if not s:
        return None

    per_unit_mb = mem_mb(s)
    if per_unit_mb is None:
        return None

    lower = s.lower()
    is_per_cpu = lower.endswith("c")
    if not is_per_cpu and lower.endswith("n") and len(lower) >= 2 and lower[-2] == "c":
        is_per_cpu = True

    if not is_per_cpu:
        return float(per_unit_mb / 1024.0)

    try:
        cpus = int(alloc_cpus)
    except (TypeError, ValueError):
        return None

    if cpus < 0:
        return None

    return float(per_unit_mb * cpus / 1024.0)
