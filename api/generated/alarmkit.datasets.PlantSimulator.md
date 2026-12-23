> Reaction–separation–purification plant with alarms and an operator model. Simulated operating time. Sampling time in seconds. Mean time between faults in hours (exponential inter-arrival).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html

# alarmkit.datasets.PlantSimulator

classalarmkit.datasets.PlantSimulator(*days=7.0*, *dt=5.0*, *fault_interval=3.0*, *faults=None*, *mode_interval=12.0*, *operator_skill=0.75*, *nuisance=True*, *margin=0.3*, *state_based=False*, *start='2025-03-0306:00'*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/simulator.html#PlantSimulator)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Reaction–separation–purification plant with alarms and an operator model.

Parameters:

**days**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Simulated operating time.

**dt**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Sampling time in seconds.

**fault_interval**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Mean time between faults in hours (exponential inter-arrival).

**faults**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Fault ids that may occur (default: all eleven, see `PLANT_FAULTS`).

**mode_interval**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Mean time between operating-mode changes in hours (0 disables modes).

**operator_skill**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probability that the operator recognises a fault and acts on it.

**margin**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Distance of the HI/LO limits from the extrema of a fault-free reference day, as a fraction of its range (HH/LL: two ranges).

**state_based**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Use mode-dependent limits for the throughput-sensitive variables (`FT.F`, `MX.F`), as a rationalised system with state-based alarming would; otherwise their fixed limits raise a burst of alarms at every mode change.

**nuisance**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Configure the alarm artefacts of a non-rationalised system: a chattering alarm (no deadband on a noisy motor current), a standing alarm (a limit inside the normal range) and a redundant limit pair.

**random_state**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Seed; the same seed always gives the same plant history.

Examples

```
>>> res = PlantSimulator(days=1, random_state=0).run()
>>> res.X.shape[1], "fault_id" in res.log.columns
(26, True)

```

statichierarchy()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/simulator.html#PlantSimulator.hierarchy)

ISA-95 hierarchy: area → production unit → tag.

run()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/simulator.html#PlantSimulator.run)

Simulate and return process data, alarm log, faults and configuration.
