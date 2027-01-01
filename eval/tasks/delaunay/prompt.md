This Python code links neighbouring cells in a tissue image. `coords` is a NumPy array of cell centres with shape
`(n, 2)`, and each row of the result holds the row numbers of two linked cells:

```python
{code}
```

It works for most images, but crashes for some small or unusual regions of tissue. Fix it so that it never crashes
because of how many cells there are or how they are arranged:

* With no cells or one cell, there are no links. The result must still be an integer array with two columns.
* With two cells, they are linked.
* If all the cells lie on a straight line, in any direction, each cell is linked to the next one along the line, and to
  no others. The cells are not listed in any particular order.

Links longer than `max_edge_distance` must still be left out in every case. Results for images that already work must not
change. All cell centres are different. Keep the function name and arguments the same.

Reply with the complete corrected code in a single code block.
