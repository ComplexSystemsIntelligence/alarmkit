> Design of informative alarms. Three views of alarm design are implemented: univariate limits, deadbands and delay-timers judged by the false alarm rate (FAR), missed alarm rate (MAR) and expected detection delay (EDD), computed…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/design.html

# Alarm design

Design of informative alarms.

Three views of alarm design are implemented:

- **univariate limits, deadbands and delay-timers** judged by the false alarm rate (FAR), missed alarm rate (MAR) and expected detection delay (EDD), computed analytically with Markov chains (Adnan, Izadi & Chen, 2011) or empirically on recorded data;

- **classification-based limits**: a decision tree that separates normal operation from the faults chooses *which* variables to alarm and *where* to put the limits in one step (Dörgő, Palazoglu & Abonyi, PSEP 2021);

- **multivariate and state-based alarms**: PCA-based $T^2$/$Q$ alarms and limits that follow the operating mode.

FAR/MAR/EDD analysis, delay-timers and deadbands, decision-tree, PCA and mode-based alarms.

## Classes

| [`AlarmLimitTree`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.AlarmLimitTree.html#alarmkit.design.AlarmLimitTree)([max_depth, ...]) | Informative alarm limits from a decision tree (thesis, ch. |
|---|---|
| [`PCAAlarm`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.PCAAlarm.html#alarmkit.design.PCAAlarm)([n_components, alpha]) | PCA-based multivariate alarm on Hotelling's $T^2$ and the $Q$ (SPE) statistic. |
| [`ModeBasedLimits`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.ModeBasedLimits.html#alarmkit.design.ModeBasedLimits)([quantile, margin, ...]) | State-based (mode-dependent) alarm limits. |

## Functions

| [`far_mar`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.far_mar.html#alarmkit.design.far_mar)(normal, abnormal, limit[, high]) | Empirical false and missed alarm rate of a plain limit. |
|---|---|
| [`roc_table`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.roc_table.html#alarmkit.design.roc_table)(normal, abnormal[, high, n_points]) | FAR and MAR over a range of limits (the ROC curve of an alarm). |
| [`optimal_limit`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.optimal_limit.html#alarmkit.design.optimal_limit)(normal, abnormal[, high, ...]) | Limit minimising `weight*FAR+(1-weight)*MAR`. |
| [`markov_performance`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.markov_performance.html#alarmkit.design.markov_performance)(p_set_normal, ...[, ...]) | FAR, MAR and EDD of an alarm with deadband and delay-timers (Markov chain). |
| [`evaluate_alarm`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.evaluate_alarm.html#alarmkit.design.evaluate_alarm)(normal, abnormal, limit, *[, ...]) | FAR, MAR and EDD of one alarm configuration from recorded data. |
| [`design_alarm`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.design_alarm.html#alarmkit.design.design_alarm)(normal, abnormal, *[, high, ...]) | Grid search of limit, deadband and delay-timers. |
| [`detection_delays`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.detection_delays.html#alarmkit.design.detection_delays)(log, faults[, alarms, horizon]) | Delay from each fault onset to the first alarm (of `alarms`) within `horizon`. |
| [`filter_signal`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.filter_signal.html#alarmkit.design.filter_signal)(x[, kind, n]) | Causal filter of a process signal before the alarm limit is applied. |
