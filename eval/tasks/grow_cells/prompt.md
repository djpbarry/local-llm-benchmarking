Write a Python module that estimates whole cells from segmented nuclei, by growing each nucleus outwards. It can use NumPy,
SciPy and scikit-image. It must define the function `grow_cells(nuclei, distance_um, pixel_size_um)`.

**Inputs**

* `nuclei` is a 2D NumPy integer array. Each nucleus has its own positive label, and 0 is background. The labels may have
  gaps, such as 3, 7 and 500. Do not change this array.
* `distance_um` is how far to grow, in micrometres.
* `pixel_size_um` is the pixel size in micrometres as `(row spacing, column spacing)`. The two can differ.

**How to grow**

* A background pixel joins the cell of its nearest nucleus if that nucleus is no more than `distance_um` away. Otherwise, it
  stays 0. Measure from the centre of the pixel to the centre of the nearest pixel of the nucleus, in micrometres.
* Pixels that are the same distance from two nuclei can go to either.
* Pixels of a nucleus keep their label.

**What to return**

A tuple `(cells, table)`. `cells` is an integer array with the same shape and labels as `nuclei`. `table` is a list with one
dictionary for each nucleus, sorted by label, with these keys:

* `label`: an integer
* `nucleus_area_um2` and `cell_area_um2`: areas in square micrometres. The cell includes its nucleus.
* `touches_edge`: `True` if any pixel of the cell is in the first or last row or column of the image, otherwise `False`
* `neighbours`: a sorted list of the labels of the cells that share a side of at least one pixel with this cell. Touching
  only at a corner does not count.

If there are no nuclei, `cells` is all 0 and `table` is empty.

Reply with the complete module in a single code block.
