"""Convert Slurm sacct text values into numeric values.

Provides helpers for parsing duration and memory fields as returned
by the ``sacct`` command.
"""

import re


def duration_s(text):
    """Convert a Slurm duration string to seconds.

    The expected format is ``[days-][hours:]minutes:seconds[.fraction]``.
    Returns *None* if *text* is *None*, empty, or a non-numeric word
    (e.g. ``UNLIMITED``).
    """
    if text is None or text == '':
        return None

    # Reject non-numeric words such as UNLIMITED, CANCELLED, etc.
    if not re.match(r'^\d', text):
        return None

    days = 0
    # Handle optional "days-" prefix
    if '-' in text:
        days_part, text = text.split('-', 1)
        days = int(days_part)

    parts = text.split(':')
    if len(parts) == 2:
        minutes = int(parts[0])
        seconds = float(parts[1])
    elif len(parts) == 3:
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
    elif len(parts) == 1:
        # Treat a bare number as seconds
        seconds = float(parts[0])
    else:
        return None

    return days * 86400 + (locals().get('hours', 0) * 3600) + minutes * 60 + seconds


def mem_mb(text):
    """Convert a Slurm memory string to megabytes (float).

    Accepted units: K, M, G, T, P (multiples of 1024).
    A trailing ``n`` (per node) or ``c`` (per CPU) is ignored.
    A value with no unit is interpreted as bytes.
    Returns *None* if *text* is *None* or empty.
    """
    if text is None or text == '':
        return None

    stripped = text

    # Remove trailing per-node / per-cpu marker
    if stripped[-1] in ('n', 'c'):
        stripped = stripped[:-1]

    # Extract unit (last character if it is a recognised unit letter)
    unit = ''
    if stripped and stripped[-1] in 'KMGTP':
        unit = stripped[-1]
        stripped = stripped[:-1]

    try:
        value = float(stripped)
    except ValueError:
        return None

    # Multiplier: unit → MB
    multipliers = {
        '':    1.0 / (1024 * 1024),  # bytes  → MB
        'K':   1.0 / 1024,           # KB     → MB
        'M':   1.0,                  # MB     → MB
        'G':   1024.0,               # GB     → MB
        'T':   1024.0 * 1024,        # TB     → MB
        'P':   1024.0 * 1024 * 1024, # PB     → MB
    }

    return value * multipliers[unit]


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for the whole job in gigabytes.

    *text* uses the same format as :func:`mem_mb`.  If the value is
    expressed per CPU (trailing ``c``), it is multiplied by *alloc_cpus*
    before conversion to GB.

    Returns *None* if *text* is *None* or empty.
    """
    if text is None or text == '':
        return None

    per_cpu = text.endswith('c')

    mb = mem_mb(text)
    if mb is None:
        return None

    if per_cpu:
        mb *= alloc_cpus

    return mb / 1024.0
