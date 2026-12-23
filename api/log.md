> Alarm and event logs, episodes and episode sets. The AlarmLog is the data structure every other module works on: one row per annunciation (an alarm, a warning, an operator action or a system event) with the alarm state, its…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/log.html

# Alarm logs and episodes

Alarm and event logs, episodes and episode sets.

The [`AlarmLog`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.AlarmLog.html#alarmkit.log.AlarmLog) is the data structure every other module works on: one row per annunciation (an alarm, a warning, an operator action or a system event) with the alarm state, its activation and return-to-normal times and optional attributes. [`EpisodeSet`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.EpisodeSet.html#alarmkit.log.EpisodeSet) holds traces or alarm floods as sequences of states, the input of the sequence miners, flood analysis, predictors and classifiers.

AlarmLog, Episode and EpisodeSet: the data model of alarm and event logs.

## Classes

| [`AlarmLog`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.AlarmLog.html#alarmkit.log.AlarmLog)(data, *[, alarm, tag, condition, ...]) | An alarm and event (A&E) log. |
|---|---|
| [`Episode`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.Episode.html#alarmkit.log.Episode)(states, times[, ends, label, meta]) | A trace or an alarm flood: states with activation (and end) times. |
| [`EpisodeSet`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.EpisodeSet.html#alarmkit.log.EpisodeSet)(episodes) | A collection of [`Episode`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.Episode.html#alarmkit.log.Episode) objects (traces, floods, fault scenarios). |

## Functions

| [`to_timedelta`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.to_timedelta.html#alarmkit.log.to_timedelta)(value) | Convert a window specification to a [`pandas.Timedelta`](https://pandas.pydata.org/docs/reference/api/pandas.Timedelta.html#pandas.Timedelta). |
|---|---|

## Constants

| [`CANONICAL_COLUMNS`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.CANONICAL_COLUMNS.html#alarmkit.log.CANONICAL_COLUMNS) | Built-in mutable sequence. |
|---|---|
