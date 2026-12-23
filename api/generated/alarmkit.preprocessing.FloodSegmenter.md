> Add a flood column with the index of the alarm flood (NaN outside floods).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.FloodSegmenter.html

# alarmkit.preprocessing.FloodSegmenter

classalarmkit.preprocessing.FloodSegmenter(*threshold=10*, *window='10min'*, *end_threshold=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#FloodSegmenter)

Bases: `_LogTransformer`

Add a `flood` column with the index of the alarm flood (NaN outside floods).
