> Similarity of alarms from their binary sequences on a time grid. Bin width of the binary matrix. Active state (needs end times) or activation instants.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.alarm_similarity.html

# alarmkit.correlation.alarm_similarity

alarmkit.correlation.alarm_similarity(*log*, ***, *freq='1min'*, *mode='active'*, *method='jaccard'*, *dilate=0*, *alarms=None*, *min_count=1*, *default_duration=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#alarm_similarity)

Similarity of alarms from their binary sequences on a time grid.

Parameters:

**freq**time-like

Bin width of the binary matrix.

**mode**{“active”, “activation”}

Active state (needs end times) or activation instants.

**dilate**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Extend every 1 by this many bins on both sides, so that alarms that annunciate within the tolerance count as co-occurring (a simple treatment of occurrence delays).

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Ignore alarms with fewer activations.
