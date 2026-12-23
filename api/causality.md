> Causality and the propagation of abnormalities between alarms and plant units. Two families of measures are provided: order-based measures from the temporal order of activations: the dependency measure of heuristic process mining…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/causality.html

# Causality and propagation

Causality and the propagation of abnormalities between alarms and plant units.

Two families of measures are provided:

- **order-based** measures from the temporal order of activations: the *dependency* measure of heuristic process mining and the *directionality* measure (difference of transition confidences) of Dörgő, Varga & Abonyi (IEEE Access 2018; thesis ch. 5). They need only the A&E log and give a weighted directed *propagation network*, whose PageRank marks the ending and whose betweenness marks the central elements of alarm cascades;

- **information-theoretic** transfer entropy of binary alarm sequences (Hu et al., 2016), with shuffle surrogates for significance.

At a higher level of the plant hierarchy (production units, areas) the same measures show how a malfunction spills over the plant.

Propagation networks, dependency, lift and transfer entropy.

## Classes

| [`PropagationNetwork`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.PropagationNetwork.html#alarmkit.causality.PropagationNetwork)([window, hierarchy, ...]) | Directed network of how alarms (or plant units) follow each other. |
|---|---|

## Functions

| [`follow_counts`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.follow_counts.html#alarmkit.causality.follow_counts)(data[, window, level_map, ...]) | Counts of ordered pairs `a⇒b`: `b`is activated after `a`within `window`. |
|---|---|
| [`dependency`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.dependency.html#alarmkit.causality.dependency)(pairs, a, b) | Dependency measure of heuristic process mining (thesis eq. |
| [`directionality`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.directionality.html#alarmkit.causality.directionality)(pairs, singles, a, b) | Difference of the transition confidences in the two directions (thesis eq. |
| [`transfer_entropy`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.transfer_entropy.html#alarmkit.causality.transfer_entropy)(x, y[, k, lag]) | Transfer entropy from binary sequence `x` to `y` in bits. |
| [`transfer_entropy_matrix`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.transfer_entropy_matrix.html#alarmkit.causality.transfer_entropy_matrix)(log[, alarms, freq, ...]) | Transfer entropy between all pairs of alarms (long table). |
| [`granger_causality`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.granger_causality.html#alarmkit.causality.granger_causality)(x, y[, order]) | Does the past of `x` improve the linear prediction of `y`? (Granger causality.) |
| [`granger_matrix`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.granger_matrix.html#alarmkit.causality.granger_matrix)(X[, order, step, alpha]) | Pairwise Granger causality of process variables. |
