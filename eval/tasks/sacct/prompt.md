Write a Python module that converts text values from Slurm's `sacct` command into numbers. Use only the standard library.
It must define these three functions:

1. `duration_s(text)` returns a duration in seconds, as a float.
   * The format is `[days-][hours:]minutes:seconds[.fraction]`, for example `01:30`, `02:00:00`, `1-02:03:04` or `00:01.500`.
   * Return `None` if `text` is `None`, empty, or a word such as `UNLIMITED`.
2. `mem_mb(text)` returns an amount of memory in MB, as a float.
   * The value may end in `K`, `M`, `G` or `T`, for example `728064K` or `2.5G`. These are multiples of 1024. A value with no unit is in bytes.
   * Older versions of Slurm add `n` (per node) or `c` (per CPU) to the end, for example `4Gn` or `4000Mc`. This function ignores them.
   * Return `None` if `text` is `None` or empty.
3. `req_mem_gb(text, alloc_cpus)` returns the memory requested for a whole job in GB (1024 MB), as a float.
   * `text` has the same format as for `mem_mb`. If it ends in `c`, multiply by `alloc_cpus`, which is an integer. Otherwise, do not.
   * Return `None` if `text` is `None` or empty.

Reply with the complete module in a single code block.
