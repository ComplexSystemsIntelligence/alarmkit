> Multi-temporal mining over the levels of the plant hierarchy (thesis, ch. 5). Mining starts at the top level (e.g. production units).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.HierarchicalTemporalMiner.html

# alarmkit.patterns.HierarchicalTemporalMiner

classalarmkit.patterns.HierarchicalTemporalMiner(*hierarchy*, *levels=('punit','alarm')*, *window='60s'*, *min_support=0.01*, *min_confidence=0.01*, *min_count=5*, *max_length=4*, *max_duration=None*, *relations=('E','B','D','O')*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#HierarchicalTemporalMiner)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Multi-temporal mining over the levels of the plant hierarchy (thesis, ch. 5).

Mining starts at the top level (e.g. production units). On every lower level a candidate pattern is kept only if its image one level up (each state replaced by its parent, same predicates) is frequent there. This prevents spurious patterns between distant units of a large plant and shows how a malfunction spills over from unit to unit, and through which units and sensors.

Parameters:

**hierarchy**`PlantHierarchy`

**levels**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

From the top down; `"tag"` and `"alarm"` are allowed as the lowest levels.

**window, min_support, min_confidence, min_count, max_length, max_duration**

As in [`MultiTemporalMiner`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.MultiTemporalMiner.html#alarmkit.patterns.MultiTemporalMiner) (applied on every level).

Attributes:

**patterns_**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Level → patterns DataFrame.

crossings(*level*, *parent_level*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#HierarchicalTemporalMiner.crossings)

1-length patterns of `level` whose two states belong to different parents (Tables 5.2–5.3).
