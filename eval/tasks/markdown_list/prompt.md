This Python function writes part of a Markdown report:

```python
{code}
```

The text in `data_gaps` comes from a language model. Sometimes it is a sentence, which works. Sometimes it is a list, and
then the items run together in the report, like this:

```
- **Additional data that would help:** - Raw image tiles. - Cell boundaries; - A second sample.
```

It should look like this:

```
- **Additional data that would help:**
  - Raw image tiles.
  - Cell boundaries;
  - A second sample.
```

Fix the function using these rules:

* `data_gaps` is a list only if it starts with a list marker, which is `-` or `*` followed by a space.
* The items may be on separate lines, or all on one line as above.
* In a list, a new item starts at a marker that is at the start of a line, or that follows a `.` or `;` and a space. Any
  other `-` or `*` is part of the item's text.
* Keep the text of each item as it is, including its punctuation, but without the marker.
* Anything that is not a list must give the same output as now.

Reply with the complete corrected code in a single code block.
