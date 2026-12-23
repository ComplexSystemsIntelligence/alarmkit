> Alarm configuration: the master alarm database and the plant hierarchy. The master alarm database (MAD) holds the rationalised definition of each alarm (limit, deadband, delay-timers, priority, consequence, corrective action…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/config.html

# Configuration and hierarchy

Alarm configuration: the master alarm database and the plant hierarchy.

The *master alarm database* (MAD) holds the rationalised definition of each alarm (limit, deadband, delay-timers, priority, consequence, corrective action, allowable response time). It generates alarms from process data and audits the configuration running in the control system. The *plant hierarchy* places every tag in the ISA-95 structure (area, production unit, unit), so that alarms can be analysed at any level.

Master alarm database, ISA-18.2 priority matrix and the ISA-95 plant hierarchy.

## Classes

| [`MasterAlarmDatabase`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.MasterAlarmDatabase.html#alarmkit.config.MasterAlarmDatabase)(data) | Rationalised alarm definitions (the alarm philosophy in table form). |
|---|---|
| [`PlantHierarchy`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.PlantHierarchy.html#alarmkit.config.PlantHierarchy)(data[, levels]) | ISA-95 style hierarchy of the plant (area → production unit → unit → tag). |

## Functions

| [`priority_from_matrix`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.priority_from_matrix.html#alarmkit.config.priority_from_matrix)(severity, response_time_min) | Priority from consequence severity and allowable response time. |
|---|---|

## Constants

| [`ISA_PRIORITY_MATRIX`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.ISA_PRIORITY_MATRIX.html#alarmkit.config.ISA_PRIORITY_MATRIX) | Two-dimensional, size-mutable, potentially heterogeneous tabular data. |
|---|---|
