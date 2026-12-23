> Performance level of an alarm system on the EEMUA 191 chart. Is the operator overloaded? Load metrics and the EEMUA chart

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.eemua_level.html

# alarmkit.kpi.eemua_level

alarmkit.kpi.eemua_level(*avg_per_10min*, *peak_per_10min*, *levels=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#eemua_level)

Performance level of an alarm system on the EEMUA 191 chart.

```
>>> eemua_level(0.5, 8), eemua_level(0.5, 60), eemua_level(4, 200), eemua_level(20, 300)
('predictive', 'robust', 'reactive', 'overloaded')

```

## Examples using `alarmkit.kpi.eemua_level`

!

[Is the operator overloaded? Load metrics and the EEMUA chart](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_01_load_metrics.html)

Is the operator overloaded? Load metrics and the EEMUA chart
