> Structural measures of a process map: is it a readable model or a “spaghetti”? The network measures that Bántay & Abonyi (2023) use to compare the process models of sub-logs: number of events and transitions, density…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_model_metrics.html

# alarmkit.operator.process_model_metrics

alarmkit.operator.process_model_metrics(*graph*, *sequences=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/operator.html#process_model_metrics)

Structural measures of a process map: is it a readable model or a “spaghetti”?

The network measures that Bántay & Abonyi (2023) use to compare the process models of sub-logs: number of events and transitions, `density`, `flow_hierarchy` (share of transitions that are on no cycle: 1 for a strictly ordered process), `global_efficiency` (mean inverse path length), and, with the `sequences` the model was mined from, the `definitive_index`$1-E_q/E_P$, where $E_P=n(n-1)$ is the number of ordered event pairs and $E_q$ the number of pairs that never occur in the same trace. An index of one means that every event co-occurs with every other: the sub-log describes one scenario.

## Examples using `alarmkit.operator.process_model_metrics`

!

[One readable process model per scenario](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)

One readable process model per scenario
