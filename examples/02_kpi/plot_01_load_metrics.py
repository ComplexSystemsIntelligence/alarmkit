"""
Is the operator overloaded? Load metrics and the EEMUA chart
============================================================

The first question of every alarm assessment is whether the operators can
handle what the alarm system sends them. The standards answer it with a
handful of load metrics and their targets. This example computes them for the
benchmark plant, looks at one week of the alarm rate, and places the two
operator consoles on the EEMUA performance chart.

Two rules of counting matter more than any formula:

* only *annunciated* alarms count, those that reached the operator; shelved
  and suppressed alarms do not;
* the load is counted *per operator position* (console), because it is a
  person who is overloaded, not a plant.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 3,
   *Measuring alarm-system performance*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 3.2, `Load-based metrics <https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#sec-3-2>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_alarm_rate, plot_eemua

res = ak.datasets.load_plant(days=28)
log = res.log

# %%
# The metrics and their targets
# -----------------------------
#
# ``load_metrics`` with ``by="console"`` returns the metrics of the busiest
# console. ``isa_benchmark`` compares them with the targets of ISA-18.2 and
# labels each as ``ok``, ``above target`` or ``action`` (more than twice the
# target).

# [snippet:load]
m = ak.kpi.load_metrics(log, by="console")          # worst operator position
print(m.round(2))
bench = ak.isa_benchmark(log, by="console")
print(bench[["metric", "value", "target", "status"]].round(2).to_string(index=False))
# [/snippet:load]

# %%
# Reading the table line by line:
#
# * **Average rates.** 2.8 alarms per ten minutes, 17 per hour, 405 per day,
#   against targets of 1, 6 and 150. The operator of this console receives an
#   alarm every three and a half minutes around the clock. If each needs only
#   a minute of attention, a third of the shift goes to the alarm list.
# * **Peaks.** The worst ten minutes contained 22 alarms (target: at most 10).
#   The average and the peak measure different things: the average is the
#   background burden, the peak is what happens in an upset.
# * **Floods.** The console spends 13 % of the time in alarm floods (target:
#   below 1 %), in 91 separate floods: more than three a day.
# * **Concentration.** The ten most frequent alarms cause 78 % of the load
#   (target: about 5 %). This is the only good news in the table: fixing ten
#   alarms would remove most of the problem.
# * **Stale alarms** are within the target, and one alarm chatters.
#
# Alarm rate and floods
# ---------------------
#
# The metrics are summaries of the alarm-rate curve, and the curve shows what
# they hide. The dashed line is the flood threshold of ten alarms in ten
# minutes, the dotted line the target of one.

week = log.filter(start="2025-03-10", end="2025-03-17")
plot_alarm_rate(week, "10min", by="console")
plt.legend(fontsize=7, frameon=False)

# %%
# The rate is almost never below the target line, so the problem is not a few
# bad days: the background load itself is too high. On top of it come bursts
# several times a day, on both consoles at once, which is the signature of
# disturbances that cross the boundary between the two operators.
#
# The EEMUA chart
# ---------------
#
# A single average cannot tell a well-designed system in a disturbed plant
# from a badly designed system in a quiet one. EEMUA 191 therefore plots the
# average rate against the peak rate and divides the plane into five regions:
# *overloaded*, *reactive*, *stable*, *robust* and *predictive*.

# [snippet:eemua]
points = {}
for c in ("C1", "C2"):
    mc = ak.kpi.load_metrics(log.filter(console=c))
    points[f"console {c}"] = (mc["avg_per_10min"], mc["peak_per_10min"])
    print(c, round(mc["avg_per_10min"], 2), int(mc["peak_per_10min"]),
          ak.kpi.eemua_level(mc["avg_per_10min"], mc["peak_per_10min"]))
plot_eemua(points)
# [/snippet:eemua]
plt.show()

# %%
# Both consoles are *reactive*: the operators can follow the alarms in steady
# operation but fall behind in every upset. C1 carries the higher average, C2
# the higher peak, so the two would need different remedies: C1 a lower
# background (nuisance alarms), C2 protection against bursts (floods).
#
# .. rubric:: Take-away
#
# Load metrics say *that* the operators are overloaded and how badly. They do
# not say why, and they do not say whether the alarms are good ones. The next
# example looks for the alarms responsible.
