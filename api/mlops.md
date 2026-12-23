> From analysis to operation: validation, model cards, monitoring and the online assistant.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/mlops.html

# Operation and MLOps

From analysis to operation: validation, model cards, monitoring and the online assistant.

The models of alarm management live in a changing plant: limits are moved, equipment is replaced, operating modes come and go, and the performance of an alarm system decays (thesis ch. 2). This module closes the loop:

- [`EpisodeSplit`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.EpisodeSplit.html#alarmkit.mlops.EpisodeSplit) validates on later episodes than it trains on;

- [`ModelCard`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.ModelCard.html#alarmkit.mlops.ModelCard), [`save_model()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.save_model.html#alarmkit.mlops.save_model), [`load_model()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.load_model.html#alarmkit.mlops.load_model) document and version the models;

- [`KPIDriftMonitor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.KPIDriftMonitor.html#alarmkit.mlops.KPIDriftMonitor) watches daily KPIs for a change (Page–Hinkley test);

- [`OnlineAssistant`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.OnlineAssistant.html#alarmkit.mlops.OnlineAssistant) applies suppression rules, flood recognition, prediction and action recommendation event by event, as a control-room application would;

- [`benchmark()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.benchmark.html#alarmkit.mlops.benchmark) runs the standard task suite on a dataset.

Time-aware validation, model cards, drift monitoring, online assistant, benchmark.

## Classes

| [`EpisodeSplit`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.EpisodeSplit.html#alarmkit.mlops.EpisodeSplit)([n_splits, gap]) | Forward-chaining split of time-ordered episodes. |
|---|---|
| [`ModelCard`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.ModelCard.html#alarmkit.mlops.ModelCard)(name, task[, version, created, ...]) | Documentation of a deployed alarm-management model. |
| [`KPIDriftMonitor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.KPIDriftMonitor.html#alarmkit.mlops.KPIDriftMonitor)([delta, threshold, direction]) | Detect a lasting change in alarm KPIs with the Page–Hinkley test. |
| [`OnlineAssistant`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.OnlineAssistant.html#alarmkit.mlops.OnlineAssistant)([rules, predictor, ...]) | Event-by-event operator support. |

## Functions

| [`save_model`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.save_model.html#alarmkit.mlops.save_model)(model, path[, card]) | Save a model (pickle) with its model card (JSON and Markdown) into a directory. |
|---|---|
| [`load_model`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.load_model.html#alarmkit.mlops.load_model)(path) | Load a model saved by [`save_model()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.save_model.html#alarmkit.mlops.save_model); returns `(model,card)`. |
| [`benchmark`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.benchmark.html#alarmkit.mlops.benchmark)(data, *[, label, split, random_state]) | The standard task suite of alarmkit on one dataset. |
| [`time_split`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.time_split.html#alarmkit.mlops.time_split)(log[, fraction]) | Split a log at the time that leaves `fraction` of the span in the first part. |
