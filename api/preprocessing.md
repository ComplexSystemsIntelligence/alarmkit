> Cleaning of alarm logs and feature extraction for scikit-learn models. Log transformers take and return AlarmLog objects and compose in a sklearn.pipeline.Pipeline;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/preprocessing.html

# Cleaning and features

Cleaning of alarm logs and feature extraction for scikit-learn models.

Log transformers take and return [`AlarmLog`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.AlarmLog.html#alarmkit.log.AlarmLog) objects and compose in a [`sklearn.pipeline.Pipeline`](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html#sklearn.pipeline.Pipeline); vectorizers turn episodes (traces, floods) into numeric matrices; window transformers turn process data into the features of alarm design and early warning.

Chattering, fleeting and standing alarms, run-length and duration filters, process-data features.

## Classes

| [`ChatterFilter`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.ChatterFilter.html#alarmkit.preprocessing.ChatterFilter)([method, tau, cutoff, ...]) | Remove chattering annunciations. |
|---|---|
| [`DurationFilter`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.DurationFilter.html#alarmkit.preprocessing.DurationFilter)([min_duration, max_duration, ...]) | Drop fleeting and long-standing annunciations (thesis, ch. |
| [`DelayTimerFilter`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.DelayTimerFilter.html#alarmkit.preprocessing.DelayTimerFilter)([on_delay, off_delay, alarms]) | Apply on- and off-delay timers to a recorded log (what-if analysis). |
| [`TraceSegmenter`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.TraceSegmenter.html#alarmkit.preprocessing.TraceSegmenter)([gap, use_end]) | Add a `trace` column: event chains separated by quiet periods longer than `gap`. |
| [`FloodSegmenter`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.FloodSegmenter.html#alarmkit.preprocessing.FloodSegmenter)([threshold, window, ...]) | Add a `flood` column with the index of the alarm flood (NaN outside floods). |
| [`Deduplicator`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.Deduplicator.html#alarmkit.preprocessing.Deduplicator)([window]) | Remove repeated activations of the same alarm within `window` seconds. |
| [`BagOfAlarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.BagOfAlarms.html#alarmkit.preprocessing.BagOfAlarms)([binary, first_k, normalize, ...]) | Counts (or presence) of states in each episode — the "fingerprint" of a fault. |
| [`SequenceVectorizer`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.SequenceVectorizer.html#alarmkit.preprocessing.SequenceVectorizer)([ngram_range, binary, ...]) | n-grams of consecutive states (order-aware fingerprint of an episode). |
| [`FirstAlarmsEncoder`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.FirstAlarmsEncoder.html#alarmkit.preprocessing.FirstAlarmsEncoder)([k]) | One-hot encoding of the first `k` distinct states (first-out alarms) of each episode. |
| [`EpisodeFeatures`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.EpisodeFeatures.html#alarmkit.preprocessing.EpisodeFeatures)([coactivation, max_states, ...]) | Descriptive features of episodes: size, timing and alarm co-activation. |
| [`MaxMinWindowFeatures`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.MaxMinWindowFeatures.html#alarmkit.preprocessing.MaxMinWindowFeatures)([window]) | Rolling maxima and minima of process variables (thesis, ch. |
| [`RollingFeatures`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.RollingFeatures.html#alarmkit.preprocessing.RollingFeatures)([window, stats]) | Trailing-window statistics of process variables (mean, std, min, max, slope, last). |

## Functions

| [`extrema_dataset`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.extrema_dataset.html#alarmkit.preprocessing.extrema_dataset)(X, labels, *[, horizon, ...]) | Training set of the "max–min" alarm design (thesis, ch. |
|---|---|
