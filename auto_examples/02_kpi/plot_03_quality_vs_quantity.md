> An alarm system is usually judged by its alarm rate. This example shows why that is not enough, with a controlled experiment that no real plant can run: the same four weeks, with the same faults, operating modes and operators…

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_03_quality_vs_quantity.html

# Quality versus quantity: a rationalisation that the alarm rate does not see

An alarm system is usually judged by its alarm rate. This example shows why that is not enough, with a controlled experiment that no real plant can run: the *same* four weeks, with the same faults, operating modes and operators, are simulated twice. In the first run three alarms are badly designed (one chatters, one stands for days, one duplicates another); in the second run exactly these three are rationalised and nothing else changes.

The question: which performance indicators notice the improvement?

In the book

The method, its parameters and the reading of the results are explained in Chapter 3, *Measuring alarm-system performance*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 3.5, [Quality versus quantity](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#sec-3-5)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [plot_durations](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_durations.html#alarmkit.viz.plot_durations), [plot_eemua](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_eemua.html#alarmkit.viz.plot_eemua)

```

## Before and after

`compare_logs` computes the indicators of all seven categories for the two logs and their relative change.

```Python
before = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, nuisance=True)
after = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, nuisance=False)
cmp = [ak.rationalization.compare_logs](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.compare_logs.html#alarmkit.rationalization.compare_logs)(before.log, after.log)
rows = ["n_annunciated", "avg_per_10min", "peak_per_10min", "pct_time_in_flood", "top10_share", "eemua_level",
        "top1_alarm", "n_chattering", "n_stale", "n_shelve_actions", "pct_alarms_in_normal_operation",
        "actionability", "median_ack_time_s"]
print(cmp[cmp["metric"].isin(rows)].round(3).to_string(index=False))

```

```
  category                         metric     before      after  change_pct
      load                  n_annunciated    19263.0    17219.0     -10.611
      load                  avg_per_10min   4.777559    4.28803     -10.246
      load                 peak_per_10min       36.0       35.0      -2.778
      load              pct_time_in_flood  59.400583  18.639404     -68.621
      load                    top10_share  78.160203  77.408676      -0.962
      load                    eemua_level   reactive   reactive         NaN
diagnostic                     top1_alarm    FT.F.LO    FT.F.LO         NaN
diagnostic                   n_chattering          1          0    -100.000
diagnostic                        n_stale          7          0    -100.000
     audit               n_shelve_actions      337.0        0.0    -100.000
    design pct_alarms_in_normal_operation  78.845455  77.449329      -1.771
  operator                  actionability   0.005414   0.006621      22.291
  operator              median_ack_time_s  82.008838  80.335671      -2.040

```

Read the table in two halves.

**The indicators that every alarm report contains barely move.** The number of annunciations falls by 11 %, the average rate by 10 %, the peak from 36 to 35. The share of the ten most frequent alarms, the top bad actor and the EEMUA level (*reactive*) are unchanged. A manager who looked only at these lines would conclude that the project achieved little.

**The indicators of quality change completely.** The chattering alarm is gone, the seven stale annunciations are gone, and the operators no longer shelve anything (337 shelving actions in four weeks before, none after). The share of time above the flood threshold falls from 59 % to 19 %, because the chattering alarm no longer lifts the plant-wide rate over it. The share of alarms that are followed by an operator action rises by a fifth.

## Two charts that tell different stories

The EEMUA chart on the left is the usual summary of an alarm system; the distribution of annunciation durations on the right is rarely plotted.

```Python
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(11, 4))
[plot_eemua](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_eemua.html#alarmkit.viz.plot_eemua)({"before": before.log, "after": after.log}, ax=axes[0])
[plot_durations](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_durations.html#alarmkit.viz.plot_durations)({"before": before.log, "after": after.log}, ax=axes[1])
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 quality vs quantity](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_quality_vs_quantity_001.png)

On the EEMUA chart the two systems are neighbours. The duration histogram shows what really changed: the tall bar of annunciations that lasted a few seconds, alarms that cleared before anyone could have reacted, has disappeared.

Take-away

Rationalisation improves the *quality* of alarms, and quality is visible in chatter, stale alarms, shelving, durations and actionability, not in the count. A load target can even be met by deleting informative alarms. An assessment needs indicators from several categories, and the same holds for the methods of the later chapters: each of them should be judged by what the operator gains, not by how many alarms it removes.

**Total running time of the script:** (0 minutes 19.695 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
