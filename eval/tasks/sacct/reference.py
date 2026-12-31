# From cpu-profiling/profiling/harvest_sacct.py
import re


def duration_s(text):
    """sacct [D-][HH:]MM:SS[.fff] -> seconds (None if empty or not a duration)."""
    text = (text or "").strip()
    if not text or not text[0].isdigit():
        return None
    days = 0
    if "-" in text:
        d, text = text.split("-", 1)
        days = int(d)
    parts = [float(p) for p in text.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0.0)
    h, m, s = parts
    return days * 86400 + h * 3600 + m * 60 + s


MEM_UNITS = {"": 1 / 1024.0 ** 2, "K": 1 / 1024.0, "M": 1.0, "G": 1024.0, "T": 1024.0 ** 2}


def mem_mb(text):
    """sacct memory (e.g. 711M, 728064K, 4G; bytes if no unit) -> MB (None if empty)."""
    match = re.match(r"^\s*([0-9.]+)\s*([KMGT]?)", text or "")
    if not match:
        return None
    return float(match.group(1)) * MEM_UNITS[match.group(2)]


def req_mem_gb(text, alloc_cpus):
    """ReqMem -> GB per job. Older Slurm suffixes n (per node) or c (per CPU)."""
    mb = mem_mb(text)
    if mb is None:
        return None
    if (text or "").strip().endswith("c") and alloc_cpus:
        mb *= alloc_cpus
    return mb / 1024.0
