> Remove chattering annunciations. method="runlength" (thesis, app. 9.3): for every alarm whose (modified) chatter index exceeds cutoff, a run-length limit r^* is chosen so that the run lengths at or above it contribute less than…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.ChatterFilter.html

# alarmkit.preprocessing.ChatterFilter

classalarmkit.preprocessing.ChatterFilter(*method='runlength'*, *tau=1200.0*, *cutoff=0.05*, *min_count=10*, *merge_gap=60.0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#ChatterFilter)

Bases: `_LogTransformer`

Remove chattering annunciations.

`method="runlength"` (thesis, app. 9.3): for every alarm whose (modified) chatter index exceeds `cutoff`, a run-length limit $r^*$ is chosen so that the run lengths at or above it contribute less than `cutoff` to the index, and the first activation of every pair separated by less than $r^*$ is removed. `method="merge"`: activations of the same alarm closer than `merge_gap` seconds are merged into one annunciation (the effect of an off-delay timer).

Parameters:

**method**{“runlength”, “merge”}

**tau**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Run lengths longer than `tau` seconds are ignored (modified index).

**cutoff**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Chatter-index limit (0.05 = three alarms a minute).

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Alarms with fewer activations are left untouched.

**merge_gap**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Seconds, for `method="merge"`.

Attributes:

**thresholds_**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Run-length limit (s) of each treated alarm.
