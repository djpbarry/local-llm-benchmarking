Slurm's `sbatch --array` option refuses very long lists of task numbers, so I want to shorten them by using ranges.

Write a Bash function called `compress_indices`. Its arguments are zero or more whole numbers, each larger than the one
before. It prints them on one line, separated by commas, with every run of two or more consecutive numbers written as a
range. For example:

* `compress_indices 0 1 2 3 7 9 10` prints `0-3,7,9-10`
* `compress_indices 5` prints `5`
* `compress_indices` with no arguments prints an empty line

It must work in Bash 4.4 and cope with several thousand arguments.

Reply with only the function, in a single Bash code block. Do not include any code that calls it.
