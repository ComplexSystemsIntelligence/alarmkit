> Temporal predicate of two events with st1 <= st2 (times in seconds), or None.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.relation.html

# alarmkit.patterns.relation

alarmkit.patterns.relation(*st1*, *et1*, *st2*, *et2*, *window*, *tolerance=0.0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#relation)

Temporal predicate of two events with `st1<=st2` (times in seconds), or `None`.

```
>>> relation(0, 4, 0, 4, 10), relation(1, 4, 2, 6, 10), relation(0, 10, 2, 6, 10), relation(0, 4, 6, 8, 10)
('E', 'O', 'D', 'B')
>>> relation(0, 4, 30, 40, 10) is None
True

```
