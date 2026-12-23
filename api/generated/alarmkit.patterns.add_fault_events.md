> Insert the known faults as events (kind="event") so that patterns can start with them. faults needs start, end and an id column name + "_id" (as the fault table of PlantSimulator) or name.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.add_fault_events.html

# alarmkit.patterns.add_fault_events

alarmkit.patterns.add_fault_events(*log*, *faults*, *name='fault'*, *prefix='F'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#add_fault_events)

Insert the known faults as events (`kind="event"`) so that patterns can start with them.

`faults` needs `start`, `end` and an id column `name+"_id"` (as the fault table of [`PlantSimulator`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator)) or `name`.

## Examples using `alarmkit.patterns.add_fault_events`

!

[What follows what, and how? Multi-temporal sequences](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_01_multitemporal.html)

What follows what, and how? Multi-temporal sequences

!

[What does each fault do to the alarm system?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html)

What does each fault do to the alarm system?
