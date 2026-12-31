def same(function, cases):
    for args, want in cases:
        args = args if isinstance(args, tuple) else (args,)
        got = function(*args)
        close = got is None if want is None else got is not None and abs(got - want) < 1e-6
        assert close, f"{function.__name__}{args} gave {got!r}, not {want!r}"


def check_durations(solution):
    same(solution.duration_s, [("01:30", 90), ("02:00:00", 7200), ("12:34:56", 45296)])


def check_days(solution):
    same(solution.duration_s, [("1-02:03:04", 93784), ("10-00:00:00", 864000)])


def check_fractions(solution):
    same(solution.duration_s, [("00:01.500", 1.5), ("01:02:03.250", 3723.25)])


def check_zero_is_not_missing(solution):
    same(solution.duration_s, [("00:00:00", 0)])
    same(solution.mem_mb, [("0", 0)])


def check_no_duration(solution):
    same(solution.duration_s, [(None, None), ("", None), ("UNLIMITED", None)])


def check_memory_units(solution):
    same(solution.mem_mb, [("728064K", 711), ("711M", 711), ("2.5G", 2560), ("2T", 2097152)])


def check_memory_in_bytes(solution):
    same(solution.mem_mb, [("1048576", 1), ("524288", 0.5)])


def check_memory_suffixes(solution):
    same(solution.mem_mb, [("4Gn", 4096), ("4000Mc", 4000), (None, None), ("", None)])


def check_requested_memory(solution):
    same(solution.req_mem_gb, [
        (("4G", 8), 4), (("4Gn", 8), 4), (("4Gc", 8), 32), (("512Mc", 4), 2),
        ((None, 8), None), (("", 8), None),
    ])
