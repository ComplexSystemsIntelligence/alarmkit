> Directed network of how alarms (or plant units) follow each other. Pairs are counted when the second activation follows the first within window (thesis: 60 s for the delayed coker).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.PropagationNetwork.html

# alarmkit.causality.PropagationNetwork

classalarmkit.causality.PropagationNetwork(*window='60s'*, *hierarchy=None*, *level=None*, *min_count=3*, *min_confidence=0.05*, *min_lift=1.0*, *self_loops=False*, *net_direction=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#PropagationNetwork)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Directed network of how alarms (or plant units) follow each other.

Parameters:

**window**time-like

Pairs are counted when the second activation follows the first within `window` (thesis: 60 s for the delayed coker).

**hierarchy**`PlantHierarchy`, `optional`

Together with `level` builds the network of production units or areas.

**level**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Minimum number of occurrences of an edge.

**min_confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Minimum transition confidence of an edge.

**min_lift**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Minimum ratio of the confidence to its value under independence, $1-\exp(-n_b w/T)$ (the chance that some activation of `b` falls into a window of length $w$ when its $n_b$ activations are spread at random over the time $T$). Frequent alarms follow everything by chance; the lift removes these edges.

**self_loops**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Keep edges inside a node (useful at higher hierarchy levels).

Attributes:

**graph_**[`networkx.DiGraph`](https://networkx.org/documentation/stable/reference/classes/digraph.html#networkx.DiGraph)

Edge attributes `count`, `confidence`, `dependency`, `directionality`, `weight` (= confidence).

**edges_**`DataFrame`

centrality()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#PropagationNetwork.centrality)

PageRank (ending elements), betweenness (central elements), in/out strength.

matrix(*measure='confidence'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#PropagationNetwork.matrix)

Square matrix of an edge measure (for heat maps).

root_candidates(*k=5*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#PropagationNetwork.root_candidates)

Nodes that mostly start cascades (high out-, low in-strength).
