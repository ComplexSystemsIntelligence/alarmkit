> Counts of ordered pairs a ⇒ b: b is activated after a within window. With an EpisodeSet pairs never cross episode boundaries. Maps a state to a node (e.g. its production unit); pairs inside the same node are kept (self-loops).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.follow_counts.html

# alarmkit.causality.follow_counts

alarmkit.causality.follow_counts(*data*, *window='60s'*, *level_map=None*, *distinct=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#follow_counts)

Counts of ordered pairs `a⇒b`: `b` is activated after `a` within `window`.

Parameters:

**data**`AlarmLog` or `EpisodeSet`

With an `EpisodeSet` pairs never cross episode boundaries.

**level_map**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable), `optional`

Maps a state to a node (e.g. its production unit); pairs inside the same node are kept (self-loops).

**distinct**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Count each following node at most once per preceding activation, so that chattering does not inflate the counts.

Returns:

**pairs**`Counter`

`(a,b)->count`.

**singles**`Counter`

`a->numberofactivations`.
