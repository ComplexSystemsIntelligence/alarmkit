> Alarm-system performance metrics in seven categories. Dörgő et al. (CHERD 2021; thesis ch. 2) group the data-based metrics of alarm systems by the question they answer:

Source: https://complexsystemsintelligence.github.io/alarmkit/api/kpi.html

# Performance metrics

Alarm-system performance metrics in seven categories.

Dörgő et al. (CHERD 2021; thesis ch. 2) group the data-based metrics of alarm systems by the question they answer:

- **load** — is the operator overloaded? (alarm rates, peaks, floods, priority distribution);

- **diagnostic** — which alarms cause the problems? (bad actors, chattering, fleeting and stale alarms);

- **deployment** — how far is a rationalisation project? (share of alarms rationalised, documented, prioritised);

- **scaling** — rates normalised per operator position, per time unit, per tag;

- **audit** — unauthorised changes and suppressions (deviations from the master alarm database);

- **design** — how good are the limits? (false and missed alarm rate, detection delay; needs ground truth);

- **operator** — quality from the operator’s side (actionability, acknowledgement times, shelving, parameter changes).

The first two dominate industrial practice; the thesis argues that quality (informativeness, actionability) must be measured as well, because a pure load target rewards the deletion of useful alarms.

ISA-18.2 / EEMUA 191 load metrics and the seven categories of alarm KPIs.

## Classes

| [`KPIReport`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.KPIReport.html#alarmkit.kpi.KPIReport)(log[, mad, running, by, ...]) | All seven categories of alarm-system metrics for one log. |
|---|---|

## Functions

| [`annunciated`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.annunciated.html#alarmkit.kpi.annunciated)(log) | Alarms that reached the operator: alarms and warnings that were not shelved or suppressed. |
|---|---|
| [`alarm_rate`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.alarm_rate.html#alarmkit.kpi.alarm_rate)(log[, freq, by]) | Annunciated alarms per time bin (per column value with `by`, e.g. `"console"`). |
| [`load_metrics`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.load_metrics.html#alarmkit.kpi.load_metrics)(log, *[, by, flood_threshold, ...]) | Load-based metrics of ISA-18.2 / EEMUA 191. |
| [`top_bad_actors`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.top_bad_actors.html#alarmkit.kpi.top_bad_actors)(log[, n]) | The most frequent annunciated alarms with their share of the total load. |
| [`priority_distribution`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.priority_distribution.html#alarmkit.kpi.priority_distribution)(log) | Share of annunciated alarms by priority (target ≈ 80/15/5 % low/medium/high). |
| [`run_lengths`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.run_lengths.html#alarmkit.kpi.run_lengths)(log) | Run lengths (s) per alarm: times between consecutive activations of the same state. |
| [`chatter_index`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chatter_index.html#alarmkit.kpi.chatter_index)(log[, tau, min_count]) | Chatter index ψ of each alarm (Kondaveeti et al., 2013; thesis app. |
| [`chattering_alarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chattering_alarms.html#alarmkit.kpi.chattering_alarms)(log[, cutoff, tau, min_count]) | Alarms whose chatter index exceeds `cutoff` (default 3 alarms/min). |
| [`fleeting_alarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.fleeting_alarms.html#alarmkit.kpi.fleeting_alarms)(log[, max_duration, min_count]) | Share of annunciations shorter than `max_duration` seconds, per alarm. |
| [`stale_alarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.stale_alarms.html#alarmkit.kpi.stale_alarms)(log[, threshold, now]) | Annunciations that stayed active longer than `threshold` (default 24 h). |
| [`standing_alarms`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.standing_alarms.html#alarmkit.kpi.standing_alarms)(log[, freq, default_duration]) | Number of alarms standing (active) in each bin — the operator's background load. |
| [`duration_statistics`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.duration_statistics.html#alarmkit.kpi.duration_statistics)(log) | Distribution summary of annunciation durations (s): quantiles and share below 10/60/200 s. |
| [`eemua_level`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.eemua_level.html#alarmkit.kpi.eemua_level)(avg_per_10min, peak_per_10min[, ...]) | Performance level of an alarm system on the EEMUA 191 chart. |
| [`isa_benchmark`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.isa_benchmark.html#alarmkit.kpi.isa_benchmark)(log, *[, by]) | Compare the log with the ISA-18.2 performance targets. |
| [`daily_kpis`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.daily_kpis.html#alarmkit.kpi.daily_kpis)(log[, freq]) | Load and diagnostic KPIs per day (or other period): the input of drift monitoring. |
| [`alarms_per_window`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.alarms_per_window.html#alarmkit.kpi.alarms_per_window)(log[, window]) | Number of annunciated alarms in the trailing `window` at each activation. |

## Constants

| [`EEMUA_LEVELS`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.EEMUA_LEVELS.html#alarmkit.kpi.EEMUA_LEVELS) | Two-dimensional, size-mutable, potentially heterogeneous tabular data. |
|---|---|
| [`ISA_TARGETS`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.ISA_TARGETS.html#alarmkit.kpi.ISA_TARGETS) | Two-dimensional, size-mutable, potentially heterogeneous tabular data. |
