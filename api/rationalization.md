> Alarm rationalisation support: the worksheet of candidates, what-if studies and before/after comparison.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/rationalization.html

# Rationalisation

Alarm rationalisation support: the worksheet of candidates, what-if studies and before/after comparison.

Rationalisation (ISA-18.2) reviews every alarm against the alarm philosophy: is it needed, is it unique, is the limit right, what is the operator expected to do, how fast, and how important is it. The data cannot decide these questions, but it can show which alarms to review first and what each change would have done to the recorded history.

Rationalisation worksheet and before-after comparison.

## Functions

| [`rationalization_worksheet`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.rationalization_worksheet.html#alarmkit.rationalization.rationalization_worksheet)(log[, mad, ...]) | One row per alarm with the evidence and suggested review actions. |
|---|---|
| [`delay_what_if`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.delay_what_if.html#alarmkit.rationalization.delay_what_if)(log[, alarms, on_delays, ...]) | Annunciations that on/off delay-timers would have removed from the recorded log. |
| [`compare_logs`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.compare_logs.html#alarmkit.rationalization.compare_logs)(before, after[, labels]) | KPIs of two periods side by side (e.g. before and after rationalisation, thesis ch. |
