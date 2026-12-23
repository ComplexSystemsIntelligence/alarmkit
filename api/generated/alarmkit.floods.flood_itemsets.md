> Frequent sets of alarms that annunciate together in floods (Apriori). Order is ignored, as in the itemset mining of Hu, Chen and Shah (2018): the result shows the groups of alarms that a single root cause tends to raise.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.flood_itemsets.html

# alarmkit.floods.flood_itemsets

alarmkit.floods.flood_itemsets(*episodes*, *min_support=0.2*, *max_size=4*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#flood_itemsets)

Frequent sets of alarms that annunciate together in floods (Apriori).

Order is ignored, as in the itemset mining of Hu, Chen and Shah (2018): the result shows the groups of alarms that a single root cause tends to raise.

Returns:

`DataFrame``with``itemset` ([`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)), `size`, `support` (`fraction``of``floods`).

## Examples using `alarmkit.floods.flood_itemsets`

!

[Which floods keep coming back? Clustering floods into types](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_02_flood_clustering.html)

Which floods keep coming back? Clustering floods into types
