> Number of displays the operator must open to follow each workflow. workflow, length, n_displays, switches (changes of display along the workflow) and displays.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.workflow_displays.html

# alarmkit.hmi.workflow_displays

alarmkit.hmi.workflow_displays(*workflows*, *display_of*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/hmi.html#workflow_displays)

Number of displays the operator must open to follow each workflow.

Parameters:

**workflows**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``sequences`, `or``DataFrame``with``a``pattern``column` (`"a>b>c"`)

**display_of**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict) or [`callable()`](https://docs.python.org/3/builtins/functions.html#callable)

Display of every event.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

`workflow`, `length`, `n_displays`, `switches` (changes of display along the workflow) and `displays`.

```
>>> :obj:`workflow_displays`\([["a", "b", "c"]], {"a": "D1", "b": "D1", "c": "D2"})[["n_displays", "switches"]]:obj:`.values.tolist`\()
    ..

```

[[2, 1]]

## Examples using `alarmkit.hmi.workflow_displays`

!

[Do the displays fit the scenarios?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html)

Do the displays fit the scenarios?
