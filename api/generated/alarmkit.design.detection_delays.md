> Delay from each fault onset to the first alarm (of alarms) within horizon. faults needs start (and optionally fault_id) columns, e.g. the faults table of PlantSimulator.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.detection_delays.html

# alarmkit.design.detection_delays

alarmkit.design.detection_delays(*log*, *faults*, *alarms=None*, *horizon='30min'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#detection_delays)

Delay from each fault onset to the first alarm (of `alarms`) within `horizon`.

`faults` needs `start` (and optionally `fault_id`) columns, e.g. the `faults` table of [`PlantSimulator`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator).

The first alarm in the window counts as the detection even if it has nothing to do with the fault: with frequent nuisance alarms a short delay may be a coincidence. Restrict `alarms` to those related to the fault, and compare with the delays from random start times in normal operation.
