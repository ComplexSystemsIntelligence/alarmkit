> The duration of an annunciation says a lot about its value. An alarm that clears in a few seconds leaves no time for a response; an alarm that stands for days has stopped meaning anything. The example

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html

# Fleeting and standing alarms, and what delay-timers would have done

The duration of an annunciation says a lot about its value. An alarm that clears in a few seconds leaves no time for a response; an alarm that stands for days has stopped meaning anything. The example

1. looks at the distribution of annunciation durations and finds the stale alarms,

2. replays on- and off-delay timers on the recorded log to see what they *would have* removed, before anything is changed in the control system,

3. removes the annunciations that are too short or too long for analysis.

In the book

The method, its parameters and the reading of the results are explained in Chapter 4, *Nuisance alarms: chattering, fleeting and standing*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 4.4, [Delay-timers and what they would have done](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#sec-4-4)

- Section 4.5, [Fleeting and standing alarms](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#sec-4-5)

```Python
import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import [plot_durations](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_durations.html#alarmkit.viz.plot_durations), [plot_heatmap](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)

log = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28).log

```

## How long do alarms last?

```Python
print([ak.kpi.duration_statistics](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.duration_statistics.html#alarmkit.kpi.duration_statistics)(log).round(3))
print([ak.kpi.stale_alarms](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.stale_alarms.html#alarmkit.kpi.stale_alarms)(log, "24h").head(3))

```

```
median           10.000
q10               5.000
q90              35.000
share_lt_10s      0.478
share_lt_60s      0.953
share_lt_200s     0.975
share_gt_1h       0.001
dtype: float64
     alarm               start                 end        duration
0  DC.T.HI 2025-03-22 15:34:10                 NaT 8 days 14:25:40
1  DC.T.HI 2025-03-13 08:21:05 2025-03-18 18:05:55 5 days 09:44:50
2  DC.T.HI 2025-03-03 06:00:05 2025-03-07 16:24:45 4 days 10:24:40

```

The median annunciation lasts 10 seconds. Almost half (48 %) are shorter than 10 seconds and 95 % are shorter than a minute. Compare this with the roughly twenty seconds an operator needs to notice and read an alarm: most annunciations of this plant are over before anyone could have reacted.

At the other end, one alarm, `DC.T.HI`, stood for four, five and more than eight days. An alarm that is active for a week is not telling the operator anything; its limit lies inside the normal range of some operating mode.

## What would delay-timers have done?

An *on-delay* raises the alarm only if the condition persists; an *off- delay* clears it only if the condition stays away. `delay_what_if` replays a grid of settings on the recorded intervals of the six worst alarms and reports the share of annunciations each setting would remove.

```Python
top = [ak.kpi.top_bad_actors](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.top_bad_actors.html#alarmkit.kpi.top_bad_actors)(log, 6)["alarm"].tolist()
wi = [ak.rationalization.delay_what_if](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.delay_what_if.html#alarmkit.rationalization.delay_what_if)(log, alarms=top, on_delays=(0, 10, 30, 60), off_delays=(0, 30, 120))
best = wi[(wi.on_delay == 10) & (wi.off_delay == 120)].set_index("alarm")["reduction"]
print(best.round(2))

```

```
alarm
K.I.HI      0.97
FT.F.LO     0.44
FT.F.HI     0.41
CO.BT.HI    0.31
CO.BT.LO    0.35
MX.F.LO     0.19
Name: reduction, dtype: float64

```

With a 10 s on-delay and a 120 s off-delay, 97 % of the annunciations of the chattering `K.I.HI` would disappear, about 40 % of those of the two feed- flow alarms, a third of the column temperature alarms. The heatmap shows the whole grid.

```Python
M = wi.pivot_table(index="alarm", columns=["on_delay", "off_delay"], values="reduction").loc[top]
M.columns = [f"on {a}s / off {b}s" for a, b in M.columns]
[plot_heatmap](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)(M, annotate=True, fmt="{:.2f}", label="share removed", vmin=0, vmax=1)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()

```

![plot 02 delays and durations](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_delays_and_durations_001.png)

Read the heatmap row by row; the rows differ in kind.

- `K.I.HI` is cured by almost any timer: a 10 s on-delay alone removes 97 %, a 30 s off-delay alone 74 %. Its annunciations are short *and* repeat quickly, the two marks of chattering.

- The flow alarms `FT.F.LO` and `FT.F.HI` do not react to a 10 s on-delay at all (0 %), so they are not spikes. A 120 s off-delay merges two fifths of them, so many repeat within minutes. Only a 60 s on-delay would remove nearly all, but a minute of delay on a flow alarm is a high price, and it would treat a symptom: these alarms follow the throughput changes of the plant, and the real remedy is a limit that depends on the operating mode.

The what-if table therefore does two things: it predicts the effect of a setting, and it tells apart the alarms that timers can fix from those that need a new limit.

## Filtering fleeting and long-standing annunciations

For analysis, annunciations shorter than 10 seconds and longer than two hours are removed, the limits used in the thesis.

```Python
clean = ak.DurationFilter(min_duration=10, max_duration="2h").fit_transform(log)
print(len(log.alarms_only()), "->", len(clean.alarms_only()), "annunciations")
[plot_durations](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_durations.html#alarmkit.viz.plot_durations)({"recorded": log, "after DurationFilter": clean})
_ = [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 delays and durations](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_delays_and_durations_002.png)

```
33433 -> 17451 annunciations

```

The filter removes 48 % of the annunciations (33,433 to 17,451), almost all of them at the short end. The histogram shows the cut on the left and the few very long annunciations that disappear on the right.

Take-away

Durations separate three kinds of nuisance that need three different remedies: chattering (off-delay or deadband), fleeting alarms (on-delay), and standing alarms (a different limit). Replaying the timers on the log is free and shows which of them is worth proposing.

**Total running time of the script:** (0 minutes 6.972 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
