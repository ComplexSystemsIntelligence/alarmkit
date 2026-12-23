> Benchmark data: the plant simulator, the bundled alkylation log and readers of public datasets. The benchmark plant simulator, the alkylation-plant log and readers of public data sets.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/datasets.html

# Data sets

Benchmark data: the plant simulator, the bundled alkylation log and readers of public datasets.

The benchmark plant simulator, the alkylation-plant log and readers of public data sets.

## Classes

| [`PlantSimulator`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator)([days, dt, fault_interval, ...]) | Reaction–separation–purification plant with alarms and an operator model. |
|---|---|
| [`SimulationResult`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.SimulationResult.html#alarmkit.datasets.SimulationResult)(X, log, faults, mad, ...[, ...]) | Output of [`PlantSimulator.run()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator.run). |

## Functions

| [`load_alkylation`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_alkylation.html#alarmkit.datasets.load_alkylation)([as_frame]) | Alarm and operator-action log of an industrial HF alkylation plant. |
|---|---|
| [`load_tep_alarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_tep_alarms.html#alarmkit.datasets.load_tep_alarms)(path, *[, time, alarm, ...]) | Read the Tennessee-Eastman-Process alarm management dataset. |
| [`load_vam_floods`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_vam_floods.html#alarmkit.datasets.load_vam_floods)(path, *[, sequence, time, ...]) | Read the VAM alarm-flood sequence dataset (Chen & Hu, IEEE DataPort, doi:10.21227/031m-r471). |
| [`load_swat`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_swat.html#alarmkit.datasets.load_swat)(path, *[, time, label, ...]) | Read the SWaT testbed data and turn it into an alarm log (thesis, ch. |
| [`make_alarm_sequences`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.make_alarm_sequences.html#alarmkit.datasets.make_alarm_sequences)([n_per_class, ...]) | Labelled alarm sequences from fault templates (quick tests and didactic examples). |
| [`load_plant`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)([days, random_state, ...]) | Simulate (and cache) the benchmark plant of [`PlantSimulator`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator). |
| [`load_vam_sequences`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_vam_sequences.html#alarmkit.datasets.load_vam_sequences)([dataset, relations, ...]) | Alarm sequences of the vinyl-acetate benchmark of Dörgő, Pigler & Abonyi (J. |

## Constants

| [`PLANT_FAULTS`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PLANT_FAULTS.html#alarmkit.datasets.PLANT_FAULTS) | Built-in mutable sequence. |
|---|---|
| [`PLANT_VARIABLES`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PLANT_VARIABLES.html#alarmkit.datasets.PLANT_VARIABLES) | Built-in mutable sequence. |
