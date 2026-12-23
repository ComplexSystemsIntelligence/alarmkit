> Every alarm limit is a compromise. Process variables are noisy, and the values they take in normal operation overlap with the values they take during a fault.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html

# Where to put a limit: false alarms, missed alarms and detection delay

Every alarm limit is a compromise. Process variables are noisy, and the values they take in normal operation overlap with the values they take during a fault. A limit close to the normal range catches the fault early but raises false alarms; a limit far away is quiet but misses the fault or detects it late. Deadbands and delay-timers move the compromise.

The example takes one alarm of the benchmark plant, the high alarm of the reactor temperature, and one fault, the stuck coolant valve, and

1. computes the false alarm rate (FAR) and missed alarm rate (MAR) of every possible limit;

2. adds deadbands and delay-timers and computes FAR, MAR and the expected detection delay (EDD) with the Markov-chain analysis of Adnan, Izadi and Chen;

3. tries a moving-average filter on the signal as an alternative.

FAR is the share of *normal* samples on the alarm side of the limit; MAR is the share of *faulty* samples on the normal side.

In the book

The method, its parameters and the reading of the results are explained in Chapter 5, *Designing informative alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 5.1, [False alarms, missed alarms and delay](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#sec-5-1)

```Python
import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE), [plot_far_mar](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_far_mar.html#alarmkit.viz.plot_far_mar)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28)

```

## One limit, two error rates

```Python
x = res.X["R.T"]
normal = x[res.labels == 0].to_numpy()
abnormal = x[res.labels == 3].to_numpy()          # reactor coolant valve stuck closed
table = [ak.design.roc_table](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.roc_table.html#alarmkit.design.roc_table)(normal, abnormal, high=True)
best = [ak.design.optimal_limit](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.optimal_limit.html#alarmkit.design.optimal_limit)(normal, abnormal, weight=0.5)
current = res.mad.limits()["R.T"]["HI"]
print("current HI limit", round(current, 2), "-> FAR/MAR", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([ak.design.far_mar](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.far_mar.html#alarmkit.design.far_mar)(normal, abnormal, current), 3))
print("balanced limit  ", round(best, 2), "-> FAR/MAR", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)([ak.design.far_mar](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.far_mar.html#alarmkit.design.far_mar)(normal, abnormal, best), 3))
[plot_far_mar](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_far_mar.html#alarmkit.viz.plot_far_mar)(table, chosen=current)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()

```

![plot 01 far mar](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_far_mar_001.png)

```
current HI limit 161.03 -> FAR/MAR [0.005 0.083]
balanced limit   160.5 -> FAR/MAR [0.016 0.04 ]

```

The configured limit (161.03, set outside everything seen on a fault-free day) gives false alarms in 0.5 % of the normal samples and misses 8.3 % of the faulty ones. The *balanced* limit, half a degree lower at 160.5, halves the missed alarms (4.0 %) at the price of three times as many false alarms (1.6 %).

The left panel shows both rates as a function of the limit: they cross, and no limit makes both small. The right panel is the ROC curve, the same information as detection rate against false alarm rate. Neither limit is “right”. Which one to choose depends on what a missed alarm costs, and that is a question for the rationalisation team, not for statistics. 1.6 % false alarms sounds small, but with a five-second scan it is a false annunciation every five minutes.

## Deadband and delay-timers

A limit alone cannot do better than the ROC curve. Timers can: an *on-delay* of n samples raises the alarm only after n consecutive exceedances, an *off- delay* clears it only after m consecutive normal samples. `design_alarm` evaluates a grid of deadbands and delays at the balanced limit and sorts the settings by a weighted cost of FAR, MAR and delay.

```Python
grid = [ak.design.design_alarm](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.design_alarm.html#alarmkit.design.design_alarm)(normal, abnormal, limits=[best], deadbands=(0.0, 0.5, 1.0),
                              on_delays=(1, 2, 3, 5), off_delays=(1, 3), weights=(1, 1, 0.01))
print(grid.head(6).round(4).to_string(index=False))

```

```
   limit  deadband  on_delay  off_delay    far    mar    edd   cost
160.5004       0.0         2          3 0.0007 0.0001 2.1263 0.0221
160.5004       0.5         2          3 0.0032 0.0000 2.1263 0.0245
160.5004       0.5         3          3 0.0001 0.0000 3.2562 0.0326
160.5004       1.0         3          1 0.0002 0.0000 3.2562 0.0328
160.5004       0.0         3          3 0.0000 0.0002 3.2562 0.0328
160.5004       1.0         2          1 0.0121 0.0000 2.1263 0.0334

```

The best setting is a two-sample on-delay with a three-sample off-delay and no deadband: the false alarm rate falls from 1.6 % to 0.07 %, the missed alarm rate to 0.01 %, and the expected detection delay is 2.1 samples, about ten seconds. Both error rates improved by more than a factor of twenty, for ten seconds of delay. This is why the standards recommend timers before anything else.

The table is a list of candidates, not a single optimum: the second and third rows are almost as good, and the weights (here 1, 1 and 0.01 per sample of delay) are a judgement.

## The price of longer delays

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6, 3.4))
for i, db in enumerate((0.0, 0.5, 1.0)):
    g = grid[(grid.deadband == db) & (grid.off_delay == 1)].sort_values("on_delay")
    ax.plot(g["far"], g["edd"] * res.info["dt"], marker="o", color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[i], label=f"deadband {db} °C")
    for _, r in g.iterrows():
        ax.annotate(f"n={int(r.on_delay)}", (r["far"], r["edd"] * res.info["dt"]), fontsize=7, xytext=(3, 2),
                    textcoords="offset points")
ax.set_xscale("log")
ax.set_xlabel("false alarm rate")
ax.set_ylabel("expected detection delay (s)")
ax.legend(frameon=False, fontsize=8)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 far mar](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_far_mar_002.png)

Each point is an on-delay of n samples; the three curves are three deadbands. Moving right to left along a curve, every additional sample of on-delay lowers the false alarm rate by one to two orders of magnitude and adds a little more than five seconds of delay.

The deadband curves hold a warning. At this limit a wide deadband makes the undelayed alarm *worse*: an alarm raised by noise must fall a whole degree before it clears, so it stays active for a long time. A deadband protects against chatter, not against false activations.

## Filtering the signal instead of delaying the alarm

The third classical remedy smooths the signal before the limit is applied.

```Python
for n in (1, 6, 12):                                   # moving average over n samples
    far, mar = [ak.design.far_mar](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.far_mar.html#alarmkit.design.far_mar)([ak.design.filter_signal](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.filter_signal.html#alarmkit.design.filter_signal)(normal, "ma", n),
                                 [ak.design.filter_signal](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.filter_signal.html#alarmkit.design.filter_signal)(abnormal, "ma", n), 160.5)
    print(f"moving average of {n:2d} samples: FAR {far:.4f}  MAR {mar:.4f}")

```

```
moving average of  1 samples: FAR 0.0156  MAR 0.0399
moving average of  6 samples: FAR 0.0095  MAR 0.0215
moving average of 12 samples: FAR 0.0093  MAR 0.0082

```

A moving average over one minute (12 samples) lowers the false alarm rate from 1.6 % to 0.9 % and the missed alarm rate from 4.0 % to 0.8 %. The filter helps, but far less than the timers did. The reason is in the signal: the excursions of the reactor temperature across the limit are not independent measurement noise that averages out, they are slow movements of the process. Filters suit noisy measurements such as flows; timers suit short real excursions.

Take-away

A limit trades false alarms against missed alarms; timers and filters buy both back for detection delay. The Markov analysis turns the choice into three numbers per setting, so that the discussion in the rationalisation meeting is about consequences and response times and no longer about opinions on what a good limit is.

**Total running time of the script:** (0 minutes 0.535 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
