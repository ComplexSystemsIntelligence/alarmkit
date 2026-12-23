> The annunciations of each flood as an EpisodeSet. Output of detect_floods() (computed with **kw when missing). Column whose most frequent non-normal value labels the flood (e.g. "fault");

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.flood_episodes.html

# alarmkit.floods.flood_episodes

alarmkit.floods.flood_episodes(*log*, *floods=None*, *label=None*, *unique=False*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#flood_episodes)

The annunciations of each flood as an `EpisodeSet`.

Parameters:

**floods**`DataFrame`, `optional`

Output of [`detect_floods()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.detect_floods.html#alarmkit.floods.detect_floods) (computed with `**kw` when missing).

**label**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Column whose most frequent non-normal value labels the flood (e.g. `"fault"`); normal values (0, “normal”) are ignored when others exist.

**unique**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Keep only the first activation of every alarm in a flood.
