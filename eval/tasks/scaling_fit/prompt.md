Write a Python module that summarises how the running time of image segmentation methods grows with image size. It can use
the standard library, NumPy and pandas. It must define the function `summarise(csv_path)`.

The CSV file has one row per run, in no particular order, for example:

```
crop,model,task,status,error,voxels,bytes,median_s
c1,cellpose,nuclei,done,,1000000,4000000,2.5
c2,cellpose,nuclei,done,,8000000,32000000,9.5
c3,cellpose,nuclei,failed,out of memory,64000000,256000000,
```

`voxels` is the image size, `bytes` is the size of its raw data, and `median_s` is the running time in seconds. Any of
these three can be blank, or something that is not a finite number.

**Which rows to use**

* If several rows have the same `crop`, `model` and `task`, the run was repeated. Only the last of them counts. Ignore the
  others completely.
* A run failed if its `status` is not `done`, or if its `error` is not blank.
* Use a run for the fit if it did not fail, and both its `voxels` and `median_s` are finite numbers.

**What to return**

A list with one dictionary for each combination of `model` and `task` in the file, including any where every run failed.
Sort it by `model`, then `task`. Each dictionary has these keys:

* `model` and `task`
* `n_used`: the number of runs used for the fit
* `n_excluded`: the number of other runs, not counting the repeated ones that were ignored
* `fixed_s` and `s_per_voxel`: *a* and *b* from an ordinary least squares fit of `median_s` = *a* + *b* × `voxels`
* `gpu_hours_per_tb`: the hours needed for each extra terabyte (10^12 bytes) of raw data, from *b*. To convert voxels to
  bytes, use the median of `bytes` / `voxels` over the runs used for the fit, leaving out runs where `bytes` is blank or
  not a finite number.
* `largest_ok_voxels`: the largest `voxels` among the runs used for the fit
* `smallest_failed_voxels`: the smallest `voxels` among the failed runs, leaving out any where it is not a finite number

Use `None` for any value that cannot be worked out. In particular, a fit needs at least two different image sizes.

Reply with the complete module in a single code block.
