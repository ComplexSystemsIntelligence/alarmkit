> Output of PlantSimulator.run(). Measured process variables (DatetimeIndex). Alarms, operator actions and shelving events with ground-truth columns fault_id (0 = normal) and fault, the console (operator position), area and unit.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.SimulationResult.html

# alarmkit.datasets.SimulationResult

classalarmkit.datasets.SimulationResult(*X*, *log*, *faults*, *mad*, *hierarchy*, *modes*, *labels*, *info=<factory>*, *surges=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/simulator.html#SimulationResult)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Output of [`PlantSimulator.run()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator.run).

Attributes:

**X**`DataFrame`

Measured process variables (DatetimeIndex).

**log**`AlarmLog`

Alarms, operator actions and shelving events with ground-truth columns `fault_id` (0 = normal) and `fault`, the `console` (operator position), `area` and `unit`.

**faults**`DataFrame`

One row per fault: `fault_id`, `fault`, `start`, `end`, `action_time`.

**mad**`MasterAlarmDatabase`

The configuration that raised the alarms.

**hierarchy**`PlantHierarchy`

**modes**`Series`

Operating mode of each sample (`"low"`, `"normal"`, `"high"`).

**labels**`Series`

Fault id of each sample (0 = normal).
