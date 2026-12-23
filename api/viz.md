> Static figures of alarm management (matplotlib). Every function draws into an ax (created when missing) and returns it.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/viz.html

# Visualization

Static figures of alarm management (matplotlib).

Every function draws into an `ax` (created when missing) and returns it. Colours follow the house style of the toolbox series: Pannon blue for structure and the colour-blind safe Okabe–Ito palette for data.

Timelines, EEMUA charts, alarm-rate plots, heatmaps, networks, alignments and more.

## Functions

| [`plot_timeline`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_timeline.html#alarmkit.viz.plot_timeline)(log[, alarms, start, end, ax, ...]) | Gantt chart of annunciations: one row per state, actions as diamonds. |
|---|---|
| [`plot_alarm_rate`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alarm_rate.html#alarmkit.viz.plot_alarm_rate)(log[, freq, threshold, ...]) | Annunciated alarms per time bin, with the flood threshold and the ISA target. |
| [`plot_hdap`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_hdap.html#alarmkit.viz.plot_hdap)(log[, freq, top, ax]) | High-density alarm plot: activations of the top alarms per time bin (Kondaveeti et al. 2012). |
| [`plot_pareto`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_pareto.html#alarmkit.viz.plot_pareto)(log[, n, ax, normalize, title]) | Top bad actors (bars) and their cumulative share of the load (line). |
| [`plot_eemua`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_eemua.html#alarmkit.viz.plot_eemua)(points[, ax, levels]) | EEMUA 191 performance chart: average vs. peak alarm rate per 10 min. |
| [`plot_priority`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_priority.html#alarmkit.viz.plot_priority)(logs[, ax]) | Priority distribution of annunciated alarms, one bar per log (target 80/15/5 %). |
| [`plot_run_lengths`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_run_lengths.html#alarmkit.viz.plot_run_lengths)(log, alarm[, max_run, tau, ax]) | Run-length distribution of one alarm and its chatter index. |
| [`plot_chatter`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_chatter.html#alarmkit.viz.plot_chatter)(before[, after, cutoff, top, ...]) | Chatter indices of the worst alarms (before and after cleaning). |
| [`plot_durations`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_durations.html#alarmkit.viz.plot_durations)(logs[, ax, max_s]) | Distribution of annunciation durations (log scale), one curve per log. |
| [`plot_similarity_map`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_similarity_map.html#alarmkit.viz.plot_similarity_map)(S[, order, ax, max_labels]) | Alarm similarity colour map (ASCM): the similarity matrix with similar alarms side by side. |
| [`plot_dendrogram`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_dendrogram.html#alarmkit.viz.plot_dendrogram)(Z, labels[, ax, color_threshold]) |  |
| [`plot_sunburst`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_sunburst.html#alarmkit.viz.plot_sunburst)(log, hierarchy[, levels, ax, ...]) | Sunburst (nested pie) of the alarm load over the levels of the plant hierarchy. |
| [`plot_network`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_network.html#alarmkit.viz.plot_network)(G[, ax, node_size_by, ...]) | Directed network (propagation network, process map) with weighted edges. |
| [`plot_parallel_sequences`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_parallel_sequences.html#alarmkit.viz.plot_parallel_sequences)(patterns[, ...]) | Parallel coordinates of frequent sequences (thesis Fig. |
| [`plot_heatmap`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)(M[, ax, cmap, vmin, vmax, ...]) |  |
| [`plot_far_mar`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_far_mar.html#alarmkit.viz.plot_far_mar)(table[, chosen, axes]) | FAR and MAR against the limit (left) and the ROC curve (right). |
| [`plot_limits`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_limits.html#alarmkit.viz.plot_limits)(x, limits[, labels, ax, ...]) | A process variable with its alarm limits; abnormal periods shaded. |
| [`plot_alignment`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alignment.html#alarmkit.viz.plot_alignment)(a, b, pairs[, ax, names]) | Two alarm sequences with the matched positions of their alignment connected. |
| [`plot_confusion`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_confusion.html#alarmkit.viz.plot_confusion)(y_true, y_pred[, labels, ax, ...]) |  |
| [`plot_embedding`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_embedding.html#alarmkit.viz.plot_embedding)(pca[, ax, top]) | Alarms on the first two principal components of the LSTM embedding; the most significant labelled. |
| [`plot_suppression`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_suppression.html#alarmkit.viz.plot_suppression)(report[, ax]) | Share of the annunciations of each alarm that the rules predicted (thesis Fig. |
| [`plot_fault_complexity`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_fault_complexity.html#alarmkit.viz.plot_fault_complexity)(df[, ax]) | Faults by the number and the maximal length of their characteristic sequences (thesis Fig. |
| [`plot_drift`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_drift.html#alarmkit.viz.plot_drift)(values, flags[, ax, title]) |  |
| [`plot_risk`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_risk.html#alarmkit.viz.plot_risk)(risk, alarm_times[, threshold, ax]) | Predicted risk of an alarm over time with the actual activations. |
| [`plot_accuracy_curve`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_accuracy_curve.html#alarmkit.viz.plot_accuracy_curve)(curves[, x, ax]) | Accuracy of early classification against the observed time (or number of alarms). |
| [`plot_kpi_dashboard`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_kpi_dashboard.html#alarmkit.viz.plot_kpi_dashboard)(log[, title, by]) | Four-panel overview: alarm rate, bad actors, EEMUA chart and durations. |
| [`plot_process`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_process.html#alarmkit.viz.plot_process)(edges[, ax, top_edges, ...]) | Map of which alarms (left) are answered by which operator actions (right). |
| [`plot_alarm_tree`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alarm_tree.html#alarmkit.viz.plot_alarm_tree)(model[, ax, class_names, ...]) | The alarm-design tree of [`AlarmLimitTree`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.AlarmLimitTree.html#alarmkit.design.AlarmLimitTree): alarm limits at the splits, faults at the leaves. |
| [`plot_event_tree`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_event_tree.html#alarmkit.viz.plot_event_tree)(tree[, prefix, ax]) | Event tree of [`event_tree()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.event_tree.html#alarmkit.prediction.event_tree): probable continuations of a sequence. |
| [`plot_display_matrix`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_display_matrix.html#alarmkit.viz.plot_display_matrix)(G, display_of[, ax, title]) | Transition counts between events, ordered and framed by display. |

## Constants

| [`PALETTE`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE) | Built-in mutable sequence. |
|---|---|
| [`BRAND`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.BRAND.html#alarmkit.viz.BRAND) | str(object='') -> str str(bytes_or_buffer[, encoding[, errors]]) -> str |
