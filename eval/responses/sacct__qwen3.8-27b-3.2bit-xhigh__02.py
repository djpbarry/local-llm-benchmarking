import re

__all__ = ["duration_s", "mem_mb", "req_mem_gb"]

_DURATION_RE = re.compile(
    r'^\s*'
    r'(?:(?P<days>[0-9]+)-)?'
    r'(?:(?P<hours>[0-9]+):)?'
    r'(?P<minutes>[0-9]+):'
    r'(?P<seconds>[0-9]+(?:\.[0-9]+)?)'
    r'\s*$'
)

_MEM_RE = re.compile(
    r'^\s*'
    r'(?P<number>[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+))'
    r'\s*'
    r'(?P<unit>[KMGkmgTt])?'
    r'\s*'
    r'(?P<suffix>[nc])?'
    r'\s*$'
)

_MB_PER_UNIT = {
    '': 1.0 / (1024.0 * 1024.0),
    'K': 1.0 / 1024.0,
    'M': 1.0,
    'G': 1024.0,
    'T': 1024.0 * 1024.0,
}


def _parse_memory(text):
    if text is None:
        return None

    s = str(text).strip()
    if not s:
        return None

    m = _MEM_RE.match(s)
    if m is None:
        return None

    number = float(m.group('number'))
    unit = m.group('unit')
    unit = unit.upper() if unit is not None else ''
    suffix = m.group('suffix')

    return number, unit, suffix


def duration_s(text):
    """Convert a Slurm duration string to seconds."""
    if text is None:
        return None

    s = str(text).strip()
    if not s or s.upper() == 'UNLIMITED':
        return None

    m = _DURATION_RE.match(s)
    if m is None:
        return None

    days = int(m.group('days') or 0)
    hours = int(m.group('hours') or 0)
    minutes = int(m.group('minutes'))
    seconds = float(m.group('seconds'))

    return float(days * 86400 + hours * 3600 + minutes * 60 + seconds)


def mem_mb(text):
    """Convert a Slurm memory string to megabytes."""
    parsed = _parse_memory(text)
    if parsed is None:
        return None

    number, unit, _suffix = parsed
    return float(number * _MB_PER_UNIT[unit])


def req_mem_gb(text, alloc_cpus):
    """Convert a Slurm memory request to whole-job gigabytes."""
    parsed = _parse_memory(text)
    if parsed is None:
        return None

    number, unit, suffix = parsed
    mb = float(number * _MB_PER_UNIT[unit])

    if suffix == 'c':
        try:
            cpus = int(alloc_cpus)
        except (TypeError, ValueError):
            return None
        mb *= cpus

    return mb / 1024.0
