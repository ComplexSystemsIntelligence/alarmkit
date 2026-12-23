> Alarm and operator-action log of an industrial HF alkylation plant. The anonymised log published with Bántay & Abonyi (PLOS ONE, 2024) and analysed in Dörgő’s thesis (ch.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_alkylation.html

# alarmkit.datasets.load_alkylation

alarmkit.datasets.load_alkylation(*as_frame=False*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#load_alkylation)

Alarm and operator-action log of an industrial HF alkylation plant.

The anonymised log published with Bántay & Abonyi (PLOS ONE, 2024) and analysed in Dörgő’s thesis (ch. 2): 28,536 events in 3,956 traces (September–December 2020). Event codes 100–499 are alarms (states `A<code>`), codes above 1000 operator actions (`O<code>`); `tag` is the plant section of the event. The log has activation times only.

Returns:

`AlarmLog` or [`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Columns `alarm`, `tag`, `start`, `kind` (`"alarm"` or `"action"`), `trace`.

Examples

```
>>> log = load_alkylation()
>>> len(log), log.filter(kind="action").__len__() > 0
(28536, True)

```

## Examples using `alarmkit.datasets.load_alkylation`

!

[The alarm log](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_01_alarm_log.html)

The alarm log

!

[A real plant: load and actionability of the alkylation unit](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_04_alkylation.html)

A real plant: load and actionability of the alkylation unit

!

[Finding recurring patterns by compression](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_05_compression.html)

Finding recurring patterns by compression

!

[One readable process model per scenario](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)

One readable process model per scenario

!

[What comes next? Predicting the next event of a sequence](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_01_next_alarm.html)

What comes next? Predicting the next event of a sequence

!

[From the next event to scenarios: roll-outs and event trees](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)

From the next event to scenarios: roll-outs and event trees

!

[What do the operators do when an alarm comes?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_03_operator_actions.html)

What do the operators do when an alarm comes?
