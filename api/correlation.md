> Correlated and redundant alarms. Alarms that annunciate together are candidates for grouping, for designed suppression or for removal.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/correlation.html

# Correlated alarms

Correlated and redundant alarms.

Alarms that annunciate together are candidates for grouping, for designed suppression or for removal. The similarity of two alarms is measured on their binary activation (or active-state) sequences; occurrence delays are taken into account by dilating the sequences or by lagged correlation (Yang et al., 2013; Hu et al., 2015). The ordered similarity matrix is the *alarm similarity colour map* (ASCM) of Kondaveeti et al. (2012).

Binary similarity measures, lagged correlation and alarm clustering.

## Classes

| [`AlarmClusterer`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.AlarmClusterer.html#alarmkit.correlation.AlarmClusterer)([method, threshold, freq, ...]) | Groups of correlated alarms (hierarchical clustering of the similarity matrix). |
|---|---|
| [`AlarmEmbedding`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.AlarmEmbedding.html#alarmkit.correlation.AlarmEmbedding)([n_components, window, min_count]) | Unsupervised embedding of alarms from their contexts ("alarm2vec"). |

## Functions

| [`binary_similarity`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.binary_similarity.html#alarmkit.correlation.binary_similarity)(B[, method]) | Pairwise similarity of the columns of a binary matrix. |
|---|---|
| [`alarm_similarity`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.alarm_similarity.html#alarmkit.correlation.alarm_similarity)(log, *[, freq, mode, ...]) | Similarity of alarms from their binary sequences on a time grid. |
| [`lagged_correlation`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.lagged_correlation.html#alarmkit.correlation.lagged_correlation)(log, a, b, *[, freq, max_lag]) | Cross-correlation of the activation sequences of `a` and `b` over lags. |
| [`correlation_delays`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.correlation_delays.html#alarmkit.correlation.correlation_delays)(log[, alarms, freq, ...]) | Best lag and correlation for every pair of alarms (long table). |
| [`ascm_order`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.ascm_order.html#alarmkit.correlation.ascm_order)(S[, method]) | Order of the alarms that brings similar alarms next to each other (for the ASCM plot). |
| [`redundant_pairs`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.redundant_pairs.html#alarmkit.correlation.redundant_pairs)(log[, threshold]) | Pairs of alarms whose similarity exceeds `threshold` (candidates for removal or grouping). |
| [`first_out_alarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.first_out_alarms.html#alarmkit.correlation.first_out_alarms)(episodes[, labels]) | How often each alarm is the first of an episode (first-out alarm), overall and per label. |

## Constants

| [`SIMILARITY_MEASURES`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.SIMILARITY_MEASURES.html#alarmkit.correlation.SIMILARITY_MEASURES) | Built-in immutable sequence. |
|---|---|
