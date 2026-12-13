"""
The benchmark plant
===================

Industrial alarm logs are confidential, and they never say which alarm was
caused by which fault. Methods can therefore rarely be compared, and
supervised methods cannot be scored at all. The package contains a simulator
of a reaction-separation-purification plant that produces everything a real
plant records, together with the ground truth:

* process data of 26 variables, sampled every five seconds;
* the alarm log that a master alarm database raises on these data;
* an operator who acknowledges, shelves and takes corrective actions;
* for every annunciation, the fault that was active when it was raised.

The example simulates four weeks, follows one fault from the process variable
to the alarm list, and shows where the alarm load of the plant comes from.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 2,
   *Alarm data: logs, configuration, hierarchy and benchmarks*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 2.3, `The benchmark plant <https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#sec-2-3>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_limits, plot_sunburst, plot_timeline

# %%
# Four weeks of operation
# -----------------------
# ``load_plant`` runs the simulator once and caches the result. With the
# default settings the alarm system is deliberately *not* rationalised: one
# alarm chatters, one stands for days and one duplicates another, so that the
# cleaning methods of the following chapters have something to find.

# [snippet:simulate]
res = ak.datasets.load_plant(days=28)            # cached PlantSimulator(days=28, random_state=0).run()
print(res.log)
print(res.X.shape, "samples x variables;", len(res.faults), "faults;", len(res.surges), "compressor surges")
print(res.faults["fault"].value_counts().head(4))
print(res.mad)
print(res.hierarchy)
# [/snippet:simulate]

# %%
# The numbers set the scene for the whole book. Four weeks contain 33,433
# alarm annunciations, about 1,200 a day, raised by 64 configured alarms on 26
# tags. In the same period there were 175 faults, six a day. If every fault
# raised ten alarms, the faults would explain fewer than 2,000 annunciations:
# **most of the alarm load of this plant is not caused by faults.** The
# operator took 123 corrective actions and shelved alarms 337 times, more
# often than he acted. This is what a non-rationalised alarm system looks like
# in its log.
#
# A fault and its alarms
# ----------------------
# Fault 3 is a reactor coolant valve that sticks closed. The upper panel shows
# the reactor temperature with its high (HI) and high-high (HH) limits, the
# lower panel the alarms of the same hour, coloured by production unit.

# [snippet:fault]
f = res.faults[res.faults["fault_id"] == 3].iloc[0]          # reactor coolant valve stuck closed
win = res.X.loc[f["start"] - ak.to_timedelta("20min"): f["end"] + ak.to_timedelta("40min")]
lim = res.mad.limits()["R.T"]
fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), height_ratios=[1, 1.4])
plot_limits(win["R.T"], {"HI": lim["HI"], "HH": lim["HH"]}, labels=res.labels, ax=axes[0],
            title="Reactor temperature, fault 3 shaded")
plot_timeline(res.log, start=win.index[0], end=win.index[-1], ax=axes[1], color_by="punit")
# [/snippet:fault]
fig.tight_layout()

# %%
# Read the two panels together. Without cooling the reactor temperature rises
# and crosses first the HI and then the HH limit. The reactor pressure follows
# the temperature, the hot effluent overloads the cooler, and the alarms
# spread to the separator and the compressor: one cause, alarms in four
# production units within minutes. About three minutes after the onset the
# operator opens the coolant bypass, the fault ends, and the alarms return to
# normal one by one in roughly the order in which they came.
#
# This picture contains the three questions of the later chapters. Which of
# these alarms was necessary? Could the operator have known from the first two
# alarms which fault it was? And could the alarm system have warned before the
# HI limit was crossed?
#
# Where do the alarms come from?
# ------------------------------
# The sunburst distributes the annunciations over the plant hierarchy: areas
# in the inner ring, then production units, then tags.

plot_sunburst(res.log, res.hierarchy, levels=("area", "punit", "tag"))
plt.show()

# %%
# Three tags dominate. The flow alarms of the feed tank follow every change of
# throughput, the temperature alarms of the reboiler react to the setpoint
# changes of the operators, and the motor-current alarm of the compressor
# chatters whenever the compressor surges. None of the three has anything to
# do with a fault. They are a mode-dependent limit that was never adjusted, a
# limit that is too tight and a missing deadband, exactly the kinds of design
# problems that rationalisation exists to remove.
#
# .. rubric:: Take-away
#
# The benchmark plant behaves like a real, not yet rationalised plant: a few
# badly designed alarms produce most of the load, and the alarms that carry
# information about faults are a minority hidden among them. Because the fault
# behind every annunciation is known, each method of the book can be judged by
# whether it separates the two.
