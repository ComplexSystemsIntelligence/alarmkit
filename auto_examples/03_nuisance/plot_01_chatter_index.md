> A chattering alarm goes in and out of alarm many times in a short period, usually because a noisy or oscillating variable sits at its limit.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html

# Chattering alarms: the chatter index and run-length based cleaning

A chattering alarm goes in and out of alarm many times in a short period, usually because a noisy or oscillating variable sits at its limit. No operator can respond to an alarm that clears in seconds and returns in seconds, and for the analyst such an alarm contaminates every statistic of the log.

The example

1. measures chattering with the *chatter index* of Kondaveeti et al.,

2. compares the run-length distribution of a chattering and of a healthy alarm,

3. removes the chattering activations with the run-length based filter of Dörgő’s thesis, which keeps the informative activations of the same alarm.

**How the index works.** The *run length* of an alarm is the time between two consecutive activations. If an alarm activates at 0, 10, 20, 30 and 330 s, its run lengths are 10, 10, 10 and 300 s. The index weights the relative frequency of every run length by its inverse: 0.75/10 + 0.25/300 = 0.076 activations per second. Short run lengths dominate. ISA-18.2 calls an alarm chattering at three activations per minute, which is an index of 0.05.

In the book

The method, its parameters and the reading of the results are explained in Chapter 4, *Nuisance alarms: chattering, fleeting and standing*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 4.2, [Run lengths and the chatter index](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#sec-4-2)

- Section 4.3, [Run-length based cleaning](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#sec-4-3)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [plot_chatter](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_chatter.html#alarmkit.viz.plot_chatter), [plot_run_lengths](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_run_lengths.html#alarmkit.viz.plot_run_lengths)

log = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28).log

```

## The chatter index of every alarm

`tau=1200` ignores run lengths longer than twenty minutes (the *modified* index): two activations that far apart do not belong to the same episode of chattering. `chattering_alarms` adds the plain ISA-18.2 count, the number of one-minute windows with three or more activations.

```Python
ci = [ak.kpi.chatter_index](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chatter_index.html#alarmkit.kpi.chatter_index)(log, tau=1200)
print(ci.head(5).round(4))
print([ak.kpi.chattering_alarms](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chattering_alarms.html#alarmkit.kpi.chattering_alarms)(log, tau=1200).head(3).round(4).to_string(index=False))

```

```
K.I.HI     0.0719
FT.L.HH    0.0261
SP.L.HH    0.0201
CL.T.LO    0.0180
SP.P.LO    0.0171
Name: chatter_index, dtype: float64
  alarm  chatter_index  count  isa_chatter_events  chattering
 K.I.HI         0.0719  16171               11267        True
FT.L.HH         0.0261     19                   1       False
SP.L.HH         0.0201     37                   0       False

```

Exactly one alarm is above the cut-off of 0.05: `K.I.HI`, the motor- current alarm of the compressor, with an index of 0.072 and more than 11,000 one-minute windows with three or more activations. The next alarm has an index of 0.026 with only 19 activations: a rare alarm that happened to repeat quickly a few times, not a chattering one. This is why both criteria are reported, and why alarms with few activations are not treated.

## Run-length distributions

The index is a summary of the run-length distribution, and the distribution shows why an alarm chatters.

```Python
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(10, 3.2))
[plot_run_lengths](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_run_lengths.html#alarmkit.viz.plot_run_lengths)(log, "K.I.HI", tau=1200, ax=axes[0])
[plot_run_lengths](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_run_lengths.html#alarmkit.viz.plot_run_lengths)(log, "SP.L.HI", tau=1200, ax=axes[1])
fig.tight_layout()

```

![K.I.HI: ψ = 0.072 alarms/s, SP.L.HI: ψ = 0.014 alarms/s](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_chatter_index_001.png)

The chattering alarm (left) has most of its run lengths at 10 seconds, the period of the compressor surge: the current oscillates across the limit. The level alarm of the separator (right) returns after minutes or hours, each time for a new reason.

## Run-length based cleaning

Deleting `K.I.HI` from the analysis would also delete the occasions when the compressor current really was high. The filter instead finds, for each chattering alarm, a run-length limit `r*` such that the run lengths at or above it contribute less than the cut-off to the index, and drops the first activation of every pair that is closer than `r*`. From a burst of repetitions only the last activation survives.

```Python
cf = ak.ChatterFilter(tau=1200, cutoff=0.05).fit(log)
clean = cf.transform(log)
print("run-length limits:", {k: round(v, 1) for k, v in cf.thresholds_.items()})
print("K.I.HI activations:", len(log.filter(alarms=["K.I.HI"])), "->", len(clean.filter(alarms=["K.I.HI"])))
ci_after = [ak.kpi.chatter_index](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chatter_index.html#alarmkit.kpi.chatter_index)(clean, tau=1200)
print("chatter index after:", round(ci_after["K.I.HI"], 4))

```

```
run-length limits: {'K.I.HI': 15.0}
K.I.HI activations: 16508 -> 6430
chatter index after: 0.0186

```

The filter learned a limit of 15 seconds for `K.I.HI` and nothing for any other alarm. It removed 61 % of the activations of this one alarm (16,508 to 6,430) and brought its index down from 0.072 to 0.019, below the cut-off.

That single alarm accounted for almost half of all annunciations of the plant, so this one step changes every later result. The chart compares the indices before and after.

```Python
[plot_chatter](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_chatter.html#alarmkit.viz.plot_chatter)(ci, ci_after, top=12)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 chatter index](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_chatter_index_002.png)

Take-away

Chattering is measured, not guessed: the chatter index names the alarm, the run-length distribution shows its period, and the learned limit (here 15 s) is at the same time the off-delay or deadband setting to propose for the control system. The filter itself changes only the data. Run it before any other analysis of a log.

**Total running time of the script:** (0 minutes 0.638 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
