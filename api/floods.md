> Alarm floods: detection, alignment, similarity, clustering and classification. An alarm flood (ISA-18.2) starts when more than ten alarms are annunciated in ten minutes and ends when the rate falls below five per ten minutes.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/floods.html

# Alarm floods

Alarm floods: detection, alignment, similarity, clustering and classification.

An alarm flood (ISA-18.2) starts when more than ten alarms are annunciated in ten minutes and ends when the rate falls below five per ten minutes. Recurring floods have recurring root causes, so a library of past floods, compared by sequence alignment, supports the operator during a new one: which situation is this, how will it continue, what was done last time.

Detection, Smith-Waterman alignment, clustering and (early) classification of floods.

## Classes

| [`FloodClusterer`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.FloodClusterer.html#alarmkit.floods.FloodClusterer)([method, n_clusters, ...]) | Hierarchical clustering of floods on alignment similarity. |
|---|---|
| [`FloodClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.FloodClassifier.html#alarmkit.floods.FloodClassifier)([method, n_neighbors, ...]) | Nearest-neighbour flood classifier with an "unknown" option (open-set). |
| [`EarlyFloodClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.EarlyFloodClassifier.html#alarmkit.floods.EarlyFloodClassifier)([classifier]) | Classify a flood while it is still developing. |

## Functions

| [`detect_floods`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.detect_floods.html#alarmkit.floods.detect_floods)(log[, threshold, window, ...]) | Alarm floods of an alarm log (ISA-18.2 definition). |
|---|---|
| [`flood_episodes`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.flood_episodes.html#alarmkit.floods.flood_episodes)(log[, floods, label, unique]) | The annunciations of each flood as an `EpisodeSet`. |
| [`smith_waterman`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.smith_waterman.html#alarmkit.floods.smith_waterman)(a, b, *[, match, mismatch, ...]) | Local alignment score of two alarm sequences. |
| [`align`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.align.html#alarmkit.floods.align)(a, b, *[, match, mismatch, gap]) | Local alignment with traceback. |
| [`similarity_matrix`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.similarity_matrix.html#alarmkit.floods.similarity_matrix)(X[, Y, method, ...]) | Pairwise similarity of floods (or any episodes) in $[0,1]$. |
| [`flood_itemsets`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.flood_itemsets.html#alarmkit.floods.flood_itemsets)(episodes[, min_support, max_size]) | Frequent sets of alarms that annunciate together in floods (Apriori). |
| [`consensus_pattern`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.consensus_pattern.html#alarmkit.floods.consensus_pattern)(episodes[, min_fraction]) | Alarms that a group of floods share, in their typical order. |
