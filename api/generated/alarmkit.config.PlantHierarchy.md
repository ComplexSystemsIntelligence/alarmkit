> ISA-95 style hierarchy of the plant (area → production unit → unit → tag). A frame with a tag column and one column per level, or a dict {tag: (level_1, level_2,...)} together with levels.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.PlantHierarchy.html

# alarmkit.config.PlantHierarchy

classalarmkit.config.PlantHierarchy(*data*, *levels=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#PlantHierarchy)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

ISA-95 style hierarchy of the plant (area → production unit → unit → tag).

Parameters:

**data**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) or [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

A frame with a `tag` column and one column per level, or a dict `{tag:(level_1,level_2,...)}` together with `levels`.

**levels**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[`of`][`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Level names from the top down (default `["area","punit","unit"]`).

Examples

```
>>> h = PlantHierarchy({"TI1": ("A", "R1"), "PI2": ("A", "C1")}, levels=["area", "punit"])
>>> h.of("TI1.HI", "punit"), h.of("PI2", "area")
('R1', 'A')

```

annotate(*log*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#PlantHierarchy.annotate)

Add one column per hierarchy level to a log.

of(*state*, *level*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#PlantHierarchy.of)

Ancestor of a state (or tag) at a level; `level="tag"` returns the tag.

roll_up(*log*, *level*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#PlantHierarchy.roll_up)

Replace every state of a log with its ancestor at `level`.

up(*name*, *from_level*, *to_level*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#PlantHierarchy.up)

Ancestor at `to_level` of a node named at `from_level` (a state, tag or a level value).
