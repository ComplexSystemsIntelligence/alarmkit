> Data-driven design of operator displays (human–machine interfaces). An operator handles an event scenario well if everything it needs is on one display.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/hmi.html

# Operator displays

Data-driven design of operator displays (human–machine interfaces).

An operator handles an event scenario well if everything it needs is on one display. Bántay & Abonyi (Applied Sciences, 2024) turned this principle of the ISA-101 standard into a measurable design problem: the typical scenarios (*workflows*) are the frequent sequences of alarms and operator actions, the events and their transitions form a network, and a good set of displays is a partition of this network into communities that are dense inside and weakly connected to each other, each small enough to be overseen.

- [`workflow_displays()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.workflow_displays.html#alarmkit.hmi.workflow_displays) — how many displays each workflow needs;

- [`display_coefficient()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.display_coefficient.html#alarmkit.hmi.display_coefficient) — the sum of external/internal transition ratios of the displays (the objective of the paper, lower is better);

- [`DisplayDesigner`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.DisplayDesigner.html#alarmkit.hmi.DisplayDesigner) — proposes displays by community detection under a size limit and compares them with the existing assignment.

Workflows, display coefficient and data-driven design of operator displays.

## Classes

| [`DisplayDesigner`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.DisplayDesigner.html#alarmkit.hmi.DisplayDesigner)([max_events, min_events, ...]) | Propose operator displays from the event scenarios of a log. |
|---|---|

## Functions

| [`transition_graph`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.transition_graph.html#alarmkit.hmi.transition_graph)(sequences[, min_count]) | Directed graph of the directly-follows transitions of a set of sequences (edge attribute `count`). |
|---|---|
| [`workflow_displays`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.workflow_displays.html#alarmkit.hmi.workflow_displays)(workflows, display_of) | Number of displays the operator must open to follow each workflow. |
| [`display_coefficient`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.display_coefficient.html#alarmkit.hmi.display_coefficient)(G, display_of[, weight]) | Community coefficient of a display assignment: $\sum_i V_{ext}(D_i)/V_{int}(D_i)$. |
