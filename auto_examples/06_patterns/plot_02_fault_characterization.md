> If the times of the faults are known, from a simulator as here or from the incident records of a plant, they can be put into the log as events.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html

# What does each fault do to the alarm system?

If the times of the faults are known, from a simulator as here or from the incident records of a plant, they can be put into the log as events. The frequent sequences that start with a fault event then describe its consequences, and two questions can be answered with numbers:

- **How complex is a fault?** The number of sequences it starts and their length say how much the operator has to take in.

- **Which faults look alike?** Faults whose traces contain the same alarms are hard to tell apart from the alarm list.

In the book

The method, its parameters and the reading of the results are explained in Chapter 7, *Mining temporal patterns and suppressing predictable alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 7.5, [Characterising faults by their alarm patterns](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-5)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [plot_fault_complexity](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_fault_complexity.html#alarmkit.viz.plot_fault_complexity), [plot_heatmap](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, state_based=True)
log = [ak.patterns.add_fault_events](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.add_fault_events.html#alarmkit.patterns.add_fault_events)(ak.ChatterFilter().fit_transform(res.log).alarms_only(), res.faults)
faults = [f"F{i}" for i in range(1, 12)]

```

## Complexity of the faults

`fault_complexity` counts, for every fault, the sequences that start with it, their maximal length and the highest confidence among them.

```Python
m = ak.MultiTemporalMiner(window="10min", min_support=0.0, min_count=3, min_confidence=0.3, max_length=3,
                          start_states=faults, max_duration=3600).fit(log)
cx = [ak.diagnosis.fault_complexity](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.fault_complexity.html#alarmkit.diagnosis.fault_complexity)(m.patterns_, faults)
print(cx.round(3).to_string(index=False))

```

```
fault  n_sequences  max_length  max_confidence  support_at_max_conf first_alarm
   F1          507           3           1.000                0.003     FT.L.HI
   F2           16           3           1.000                0.003     PH.T.HI
   F3          251           3           1.000                0.003      R.T.HI
   F4          139           3           1.000                0.002     SP.L.HI
   F5          232           3           1.000                0.002      K.P.LO
   F6            6           3           0.579                0.002      K.I.HI
   F7           59           3           1.000                0.003    CO.RF.LO
   F8          281           3           1.000                0.003      R.T.LO
   F9            7           2           0.462                0.001     SP.T.HI
  F10            9           3           0.909                0.002     DC.L.LO
  F11            4           2           1.000                0.003    R.CWT.HI

```

The eleven faults behave very differently.

- **F1** (stuck feed valve) starts more than 500 sequences and its first alarm is certain (confidence 1.0). It is impossible to miss and easy to recognise, but it buries the operator in alarms.

- **F6** and **F9** (reboiler and cooler fouling) start fewer than ten sequences, and the best of them has a confidence of about 0.5. These slow faults show up through different alarms on different occasions. No fixed alarm pattern identifies them; they need trend-based detection (limit design).

- **F11** (coolant supply temperature) starts only four sequences, but with confidence 1.0: few alarms, always the same. This is what a well-designed alarm response looks like.

## Which faults can be confused, and how do they begin?

The log is cut into traces (alarms less than 60 s apart), each trace gets the fault that was active, and `fault_similarity` compares the alarm sets of the faults. `first_alarm_types` lists how many different alarms open the traces of each fault.

```Python
traces = res.log.alarms_only().segment("60s", min_events=2)
df = res.log.to_frame()
labels = 
for e in traces:
    lab = df[(df["start"] >= e.times[0]) & (df["start"] <= e.times[-1]) & (df["fault_id"] != 0)]["fault_id"]
    labels.append(int(lab.mode().iloc[0]) if len(lab) else 0)
fault_traces = traces.with_labels(labels).filter(mask=[lab != 0 for lab in labels])
sim = [ak.diagnosis.fault_similarity](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.fault_similarity.html#alarmkit.diagnosis.fault_similarity)(fault_traces, min_share=0.3)
print([ak.diagnosis.first_alarm_types](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.first_alarm_types.html#alarmkit.diagnosis.first_alarm_types)(fault_traces).to_string(index=False))
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(11, 4.4))
[plot_fault_complexity](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_fault_complexity.html#alarmkit.viz.plot_fault_complexity)(cx, ax=axes[0])
[plot_heatmap](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)(sim, ax=axes[1], vmin=0, vmax=1, annotate=True, fmt="{:.2f}", label="Jaccard similarity of alarm sets")
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 fault characterization](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_fault_characterization_001.png)

```
fault  n_first_alarm_types most_common_first  share_most_common  episodes
    1                    2            K.I.HI           0.500000         4
   10                    2          CO.BT.LO           0.500000         2
   11                    4          R.CWT.HI           0.666667         9
    2                    3           PH.T.HI           0.625000         8
    3                    3            R.T.HI           0.444444         9
    4                    2           SP.L.HI           0.800000         5
    5                    3            K.P.LO           0.571429         7
    6                    3            K.I.HI           0.555556         9
    7                    1          CO.RF.LO           1.000000         4
    8                    4            R.T.HI           0.555556         9
    9                    5           SP.T.HI           0.333333         9

```

In the heat map most cells are light: the faults raise different alarms. The dark off-diagonal cells are the pairs an operator may confuse, such as the reboiler fouling and the stuck decanter valve (0.60), which both end in the same column alarms. For these the *order* of the first alarms has to decide; see [early fault isolation](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_02_early_isolation.html#sphx-glr-auto-examples-09-operator-plot-02-early-isolation-py).

The table of first alarms adds a caution about first-out logic: only one fault always begins with the same alarm. “The first alarm names the cause” holds for few faults.

## Take-away

- Faults with many certain sequences need **suppression** of the consequences; faults with few uncertain ones need **better detection**.

- A fault pair with similar alarm sets needs a distinguishing alarm or a sequence-based classifier.

**Total running time of the script:** (0 minutes 1.494 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
