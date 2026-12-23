> The operator’s side: actionability, responses, alarm–action process maps and recommendations. An alarm should require a response. The share of alarms followed by an operator action (actionability, thesis ch.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/operator.html

# Operator support

The operator’s side: actionability, responses, alarm–action process maps and recommendations.

An alarm should require a response. The share of alarms followed by an operator action (actionability, thesis ch. 2), the acknowledgement times and the process map of alarms and actions (Dörgő et al. 2018; Bántay, Dörgő & Abonyi, Complexity 2022) measure the quality of an alarm system from the operator’s side and turn the recorded behaviour of experienced operators into recommendations for the next situation.

Operator actions, process maps and action recommendation.

## Classes

| [`ActionRecommender`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.ActionRecommender.html#alarmkit.operator.ActionRecommender)([window, alpha]) | Recommend operator actions from the alarms of the recent past. |
|---|---|

## Functions

| [`actionability`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.actionability.html#alarmkit.operator.actionability)(log[, window, same_console]) | Share of alarms followed by an operator action within `window`(thesis ch. |
|---|---|
| [`response_times`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.response_times.html#alarmkit.operator.response_times)(log) | Acknowledgement delay and time to return to normal of each annunciation (s). |
| [`operator_load`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.operator_load.html#alarmkit.operator.operator_load)(log[, by, freq]) | Annunciated alarms per operator position and time bin. |
| [`process_map`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_map.html#alarmkit.operator.process_map)(data[, window, min_count, kinds]) | Directly-follows map of alarms and operator actions (heuristic process mining). |
| [`handover_summary`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.handover_summary.html#alarmkit.operator.handover_summary)(log[, start, end, top]) | Facts of a shift for the handover: load, top alarms, floods, standing alarms, actions. |
| [`process_model_metrics`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_model_metrics.html#alarmkit.operator.process_model_metrics)(graph[, sequences]) | Structural measures of a process map: is it a readable model or a "spaghetti"? |
