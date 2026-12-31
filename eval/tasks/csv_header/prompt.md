This Python code reads the stage positions of microscope tiles from a CSV file, then looks up the position of one tile:

```python
{code}
```

It gives the right positions for files with no header row. For some files that do have a header row, the positions are
wrong, but there is no error message. For example, this file:

```
positionArray_1,positionArray_2,positionArray_3,positionArray_4
1,1,19.79858,6.87695,19.798711,6.876459
2,1,20.69858,6.87695,20.698702,6.876461
```

should give an x position of 19798.58 for tile 1, but `get_stage_position(positions, 1, 0, 1, 1.0)` gives 19798.711.

Find the cause and fix it. Files with no header row, or with a different header, must work too. Keep the function names
and arguments the same.

Reply with the complete corrected code in a single code block.
