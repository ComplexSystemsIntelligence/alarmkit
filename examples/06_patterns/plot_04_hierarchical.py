"""
From areas to alarms: mining along the plant hierarchy
======================================================

The benchmark plant has 85 configured alarms; a refinery has tens of
thousands. Mining all of them at once is slow, and it finds sequences between
alarms that have nothing in common except being frequent.

The plant hierarchy (area > production unit > tag > alarm) offers a way out.
Rename every alarm to its area and mine: a handful of states, quick, and the
result shows how disturbances travel between areas. Then mine the production
units, keeping only patterns whose area-level image was frequent, and so on
down to the alarms. A pattern of alarms survives only if the units they belong
to are related as well.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 7,
   *Mining temporal patterns and suppressing predictable alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 7.7, `Patterns on the levels of the plant hierarchy <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-7>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_parallel_sequences

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.DurationFilter(min_duration=10, max_duration="2h").fit_transform(ak.ChatterFilter().fit_transform(res.log))
log = log.alarms_only()

# %%
# Three levels and a flat run for comparison
# ------------------------------------------
#
# Short and very long alarms are removed first. ``crossings`` then lists the
# alarm-level patterns whose steps lie in different production units.

# [snippet:hier]
hm = ak.HierarchicalTemporalMiner(res.hierarchy, levels=("area", "punit", "alarm"), window="60s",
                                  min_count=10, min_support=0.0, min_confidence=0.02, max_length=3,
                                  max_duration=3600).fit(log)
flat = ak.MultiTemporalMiner(window="60s", min_count=10, min_support=0.0, min_confidence=0.02, max_length=3,
                             max_duration=3600).fit(log)
for lev, p in hm.patterns_.items():
    print(f"{lev:6s}: {int((p['k'] > 0).sum()):5d} patterns")
print(f"flat  : {int((flat.patterns_['k'] > 0).sum()):5d} patterns on the alarm level without the hierarchy")
cross = hm.crossings("alarm", "punit")
print(cross.head(8)[["pattern", "from_parent", "to_parent", "transition_confidence", "count"]].round(3)
      .to_string(index=False))
# [/snippet:hier]
plot_parallel_sequences(hm.patterns_["punit"], max_k=3, top=60)
plt.tight_layout()
plt.show()

# %%
# The constrained search returns 1154 alarm-level patterns against 1413 of the
# flat search with the same thresholds. The 259 missing ones are frequent
# alarm combinations whose units are *not* related at the level above:
# coincidences of busy alarms.
#
# The crossings are the most useful output. The first one says: a low reflux
# flow (condenser) overlaps a high decanter level, which overlaps a low top
# composition of the column, with confidence 0.94. Three units, one
# disturbance, and the alarm through which it leaves each unit is named.
#
# In the figure each line is a unit-level sequence, read from left to right;
# thick bundles are the main routes of disturbances through the plant.
#
# Take-away
# ---------
#
# * Mine top-down when the plant is large; the upper levels are cheap and
#   already answer "where do upsets spread?".
# * Use the crossings to place first-out indications and to find the alarm
#   that should stay when the downstream ones are suppressed.
