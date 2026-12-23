> Industrial alarm logs are confidential, and they never say which alarm was caused by which fault. Methods can therefore rarely be compared, and supervised methods cannot be scored at all.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_02_plant_simulator.html

# The benchmark plant

Industrial alarm logs are confidential, and they never say which alarm was caused by which fault. Methods can therefore rarely be compared, and supervised methods cannot be scored at all. The package contains a simulator of a reaction-separation-purification plant that produces everything a real plant records, together with the ground truth:

- process data of 26 variables, sampled every five seconds;

- the alarm log that a master alarm database raises on these data;

- an operator who acknowledges, shelves and takes corrective actions;

- for every annunciation, the fault that was active when it was raised.

The example simulates four weeks, follows one fault from the process variable to the alarm list, and shows where the alarm load of the plant comes from.

In the book

The method, its parameters and the reading of the results are explained in Chapter 2, *Alarm data: logs, configuration, hierarchy and benchmarks*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 2.3, [The benchmark plant](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#sec-2-3)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [plot_limits](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_limits.html#alarmkit.viz.plot_limits), [plot_sunburst](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_sunburst.html#alarmkit.viz.plot_sunburst), [plot_timeline](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_timeline.html#alarmkit.viz.plot_timeline)

```

## Four weeks of operation

`load_plant` runs the simulator once and caches the result. With the default settings the alarm system is deliberately *not* rationalised: one alarm chatters, one stands for days and one duplicates another, so that the cleaning methods of the following chapters have something to find.

```Python
res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28)            # cached PlantSimulator(days=28, random_state=0).run()
print(res.log)
print(res.X.shape, "samples x variables;", len(res.faults), "faults;", len(res.surges), "compressor surges")
print(res.faults["fault"].value_counts().head(4))
print(res.mad)
print(res.hierarchy)

```

```
AlarmLog(33893 events: 33433 alarm, 337 event, 123 action; 72 states on 37 tags; 2025-03-03 06:00 – 2025-03-31 05:59)
(483840, 26) samples x variables; 175 faults; 124 compressor surges
fault
Coolant supply temperature high    21
Reboiler fouling                   19
Reactor temperature sensor bias    18
Feed valve stuck closed            17
Name: count, dtype: int64
MasterAlarmDatabase(64 alarms on 26 tags)
PlantHierarchy(26 tags; area: 3, punit: 11)

```

The numbers set the scene for the whole book. Four weeks contain 33,433 alarm annunciations, about 1,200 a day, raised by 64 configured alarms on 26 tags. In the same period there were 175 faults, six a day. If every fault raised ten alarms, the faults would explain fewer than 2,000 annunciations: **most of the alarm load of this plant is not caused by faults.** The operator took 123 corrective actions and shelved alarms 337 times, more often than he acted. This is what a non-rationalised alarm system looks like in its log.

## A fault and its alarms

Fault 3 is a reactor coolant valve that sticks closed. The upper panel shows the reactor temperature with its high (HI) and high-high (HH) limits, the lower panel the alarms of the same hour, coloured by production unit.

```Python
f = res.faults[res.faults["fault_id"] == 3].iloc[0]          # reactor coolant valve stuck closed
win = res.X.loc[f["start"] - ak.to_timedelta("20min"): f["end"] + ak.to_timedelta("40min")]
lim = res.mad.limits()["R.T"]
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(9, 5.5), height_ratios=[1, 1.4])
[plot_limits](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_limits.html#alarmkit.viz.plot_limits)(win["R.T"], {"HI": lim["HI"], "HH": lim["HH"]}, labels=res.labels, ax=axes[0],
            title="Reactor temperature, fault 3 shaded")
[plot_timeline](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_timeline.html#alarmkit.viz.plot_timeline)(res.log, start=win.index[0], end=win.index[-1], ax=axes[1], color_by="punit")
fig.tight_layout()

```

![Reactor temperature, fault 3 shaded](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_plant_simulator_001.png)

Read the two panels together. Without cooling the reactor temperature rises and crosses first the HI and then the HH limit. The reactor pressure follows the temperature, the hot effluent overloads the cooler, and the alarms spread to the separator and the compressor: one cause, alarms in four production units within minutes. About three minutes after the onset the operator opens the coolant bypass, the fault ends, and the alarms return to normal one by one in roughly the order in which they came.

This picture contains the three questions of the later chapters. Which of these alarms was necessary? Could the operator have known from the first two alarms which fault it was? And could the alarm system have warned before the HI limit was crossed?

## Where do the alarms come from?

The sunburst distributes the annunciations over the plant hierarchy: areas in the inner ring, then production units, then tags.

```Python
[plot_sunburst](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_sunburst.html#alarmkit.viz.plot_sunburst)(res.log, res.hierarchy, levels=("area", "punit", "tag"))
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 plant simulator](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_plant_simulator_002.png)

Three tags dominate. The flow alarms of the feed tank follow every change of throughput, the temperature alarms of the reboiler react to the setpoint changes of the operators, and the motor-current alarm of the compressor chatters whenever the compressor surges. None of the three has anything to do with a fault. They are a mode-dependent limit that was never adjusted, a limit that is too tight and a missing deadband, exactly the kinds of design problems that rationalisation exists to remove.

Take-away

The benchmark plant behaves like a real, not yet rationalised plant: a few badly designed alarms produce most of the load, and the alarms that carry information about faults are a minority hidden among them. Because the fault behind every annunciation is known, each method of the book can be judged by whether it separates the two.

**Total running time of the script:** (0 minutes 18.956 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
