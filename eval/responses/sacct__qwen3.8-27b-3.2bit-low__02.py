"""Convert text values from Slurm's sacct command into numbers."""


def duration_s(text):
    """Return a duration in seconds as a float.

    Format: [days-][hours:]minutes:seconds[.fraction]
    Returns None if text is None, empty, or a non-numeric word like UNLIMITED.
    """
    if text is None or text == "":
        return None

    text = text.strip()

    # Reject non-numeric words such as UNLIMITED, NONE, etc.
    if not any(c.isdigit() for c in text):
        return None

    days = 0

    # Handle optional days prefix
    if "-" in text:
        day_part, text = text.split("-", 1)
        days = int(day_part)
        text = text.strip()

    parts = text.split(":")
    if len(parts) == 2:
        minutes = float(parts[0])
        seconds = float(parts[1])
        hours = 0
    elif len(parts) == 3:
        hours = float(parts[0])
        minutes = float(parts[1])
        seconds = float(parts[2])
    else:
        return None

    return days * 86400.0 + hours * 3600.0 + minutes * 60.0 + seconds


def mem_mb(text):
    """Return a memory amount in MB as a float.

    Accepts suffixes K, M, G, T (powers of 1024) or no suffix (bytes).
    Trailing 'n' (per node) or 'c' (per CPU) are ignored.
    Returns None if text is None or empty.
    """
    if text is None or text == "":
        return None

    text = text.strip()

    if not text:
        return None

    # Strip trailing 'n' (per node) or 'c' (per CPU)
    if text[-1] in ("n", "c"):
        text = text[:-1]

    if not text:
        return None

    # Determine the unit multiplier
    mult = 1.0
    if text[-1] == "K":
        mult = 1024.0
        text = text[:-1]
    elif text[-1] == "M":
        mult = 1024.0 ** 2
        text = text[:-1]
    elif text[-1] == "G":
        mult = 1024.0 ** 3
        text = text[:-1]
    elif text[-1] == "T":
        mult = 1024.0 ** 4
        text = text[:-1]

    try:
        value = float(text)
    except ValueError:
        return None

    # Convert to MB (1 MB = 1024 * 1024 bytes)
    return value * mult / (1024.0 * 1024.0)


def req_mem_gb(text, alloc_cpus):
    """Return the memory requested for a whole job in GB (1024 MB) as a float.

    If text ends in 'c', the per-CPU value is multiplied by alloc_cpus.
    Returns None if text is None or empty.
    """
    if text is None or text == "":
        return None

    text = text.strip()
    per_cpu = text.endswith("c")

    mem = mem_mb(text)
    if mem is None:
        return None

    if per_cpu:
        mem *= alloc_cpus

    return mem / 1024.0
