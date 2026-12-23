> All seven categories of alarm-system metrics for one log. Needed for the deployment and audit metrics. The configuration found in the control system (audit).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.KPIReport.html

# alarmkit.kpi.KPIReport

classalarmkit.kpi.KPIReport(*log*, *mad=None*, *running=None*, *by=None*, *action_window='60s'*, *truth='fault_id'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#KPIReport)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

All seven categories of alarm-system metrics for one log.

Parameters:

**log**`AlarmLog`

**mad**`MasterAlarmDatabase`, `optional`

Needed for the deployment and audit metrics.

**running**`MasterAlarmDatabase`, `optional`

The configuration found in the control system (audit).

**by**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Column of the operator position (e.g. `"console"`).

**action_window**time-like

Window of the actionability metric (thesis: one minute).

**truth**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Column with the ground-truth state (`0`/`"normal"` = normal) for the design metrics.

Examples

```
>>> from alarmkit.datasets import load_plant
>>> rep = KPIReport(load_plant(days=2).log, by="console")
>>> sorted(rep.to_frame()["category"].unique())[:3]
['audit', 'deployment', 'design']

```

compare(*other*, *labels=('before','after')*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#KPIReport.compare)

Side-by-side comparison with another report (before/after rationalisation).

to_frame()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#KPIReport.to_frame)

Long table: `category`, `metric`, `value`.
