> Add a trace column: event chains separated by quiet periods longer than gap.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.TraceSegmenter.html

# alarmkit.preprocessing.TraceSegmenter

classalarmkit.preprocessing.TraceSegmenter(*gap='60s'*, *use_end=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#TraceSegmenter)

Bases: `_LogTransformer`

Add a `trace` column: event chains separated by quiet periods longer than `gap`.
