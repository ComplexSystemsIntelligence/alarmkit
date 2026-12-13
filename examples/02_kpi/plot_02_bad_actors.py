"""
Which alarms cause the load? Bad actors, HDAP and priorities
============================================================

A few alarms usually produce most of the alarm load. Finding them is the
cheapest improvement in alarm management, and it needs nothing but counting.
The example ranks the alarms of the benchmark plant (Pareto chart), adds the
time dimension to the ranking (high-density alarm plot) and checks whether the
priorities still carry information.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 3,
   *Measuring alarm-system performance*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 3.3, `Diagnostic metrics <https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#sec-3-3>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_hdap, plot_pareto, plot_priority

res = ak.datasets.load_plant(days=28)
log = res.log

# %%
# The Pareto chart of bad actors
# ------------------------------
#
# ``top_bad_actors`` counts the annunciated activations of every alarm and
# returns the most frequent ones with their share and cumulative share.

# [snippet:pareto]
top = ak.kpi.top_bad_actors(log, 10)
print(top.round(3).to_string(index=False))
plot_pareto(log, 10)
# [/snippet:pareto]

# %%
# Three alarms cause half of all annunciations, ten cause 78 %. More useful
# than the numbers is what the names say, because each bad actor points to a
# different kind of design problem:
#
# * ``FT.F.LO`` and ``FT.F.HI`` (40 % together) are the low and high alarms of
#   the *same* flow. A variable that is too low and too high thousands of times
#   a month has limits that do not fit the way the plant is operated: here the
#   limits were set for one throughput and the plant runs at three.
# * ``K.I.HI`` is the motor-current alarm of the compressor. It is third even
#   though the operator shelved most of its activations, a sign of chattering.
# * ``CO.BT.HI`` and ``CO.BT.LO`` are again a high/low pair, this time following
#   the setpoint changes of the column.
#
# High-density alarm plot
# -----------------------
#
# The Pareto chart has no time axis. The high-density alarm plot (HDAP) shows,
# for each of the twenty most frequent alarms, the number of activations in
# every four-hour bin on a logarithmic colour scale.

plot_hdap(log, freq="4h", top=20)

# %%
# Three patterns can be read from the plot, and each has its own remedy:
#
# * **Horizontal bands** that never fade are alarms present all the time,
#   independent of what happens in the plant: nuisance alarms.
# * **Vertical stripes** crossing many rows are periods when many alarms came
#   together: floods, the subject of a later chapter.
# * **Rows that light up together** are alarms that say the same thing and are
#   candidates for grouping or removal.
#
# Priority distribution
# ---------------------
#
# Priority tells the operator which alarm to handle first, and it can only do
# so if high priorities are rare. The usual target is about 80 % low, 15 %
# medium and 5 % high.

# [snippet:priority]
print(ak.kpi.priority_distribution(log).round(3))
plot_priority({"benchmark plant": log})
# [/snippet:priority]
plt.tight_layout()
plt.show()

# %%
# The plant is close to the target: 88 % low, 11 % medium, 1 % high. Priority
# is therefore not the problem of this alarm system; an operator who sees a
# priority-1 alarm can trust that it is exceptional.
#
# .. rubric:: Take-away
#
# The bad-actor list turns an abstract overload into a short work list. Here
# it says: fix the limits of two flows and one temperature, and stop one alarm
# from chattering. The following chapters do exactly that.
