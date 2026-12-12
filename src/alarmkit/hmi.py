"""Data-driven design of operator displays (human–machine interfaces).

An operator handles an event scenario well if everything it needs is on one
display. Bántay & Abonyi (Applied Sciences, 2024) turned this principle of
the ISA-101 standard into a measurable design problem: the typical scenarios
(*workflows*) are the frequent sequences of alarms and operator actions, the
events and their transitions form a network, and a good set of displays is a
partition of this network into communities that are dense inside and weakly
connected to each other, each small enough to be overseen.

* :func:`workflow_displays` — how many displays each workflow needs;
* :func:`display_coefficient` — the sum of external/internal transition
  ratios of the displays (the objective of the paper, lower is better);
* :class:`DisplayDesigner` — proposes displays by community detection under
  a size limit and compares them with the existing assignment.
"""

from __future__ import annotations

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from .log import as_sequences
from .patterns import run_length_compress

__all__ = ["transition_graph", "workflow_displays", "display_coefficient", "DisplayDesigner"]


def transition_graph(sequences, min_count: int = 1) -> nx.DiGraph:
    """Directed graph of the directly-follows transitions of a set of sequences (edge attribute ``count``)."""
    G = nx.DiGraph()
    for s in as_sequences(sequences):
        s = run_length_compress(s)
        G.add_nodes_from(s)
        for a, b in zip(s[:-1], s[1:]):
            if G.has_edge(a, b):
                G[a][b]["count"] += 1
            else:
                G.add_edge(a, b, count=1)
    G.remove_edges_from([(a, b) for a, b, c in list(G.edges(data="count")) if c < min_count])
    G.remove_nodes_from([n for n in list(G) if G.degree(n) == 0])       # events without a frequent transition
    return G


def workflow_displays(workflows, display_of) -> pd.DataFrame:
    """Number of displays the operator must open to follow each workflow.

    Parameters
    ----------
    workflows : list of sequences, or DataFrame with a ``pattern`` column (``"a > b > c"``)
    display_of : dict or callable
        Display of every event.

    Returns
    -------
    pandas.DataFrame
        ``workflow``, ``length``, ``n_displays``, ``switches`` (changes of
        display along the workflow) and ``displays``.

    >>> workflow_displays([["a", "b", "c"]], {"a": "D1", "b": "D1", "c": "D2"})[["n_displays", "switches"]].values.tolist()
    [[2, 1]]
    """
    f = display_of if callable(display_of) else lambda e: display_of.get(e, "?")
    if isinstance(workflows, pd.DataFrame):
        workflows = [p.split(" > ") if isinstance(p, str) else list(p) for p in workflows["pattern"]]
    rows = []
    for w in workflows:
        d = [f(e) for e in w]
        rows.append({"workflow": " > ".join(map(str, w)), "length": len(w), "n_displays": len(set(d)),
                     "switches": int(sum(a != b for a, b in zip(d[:-1], d[1:]))), "displays": sorted(set(map(str, d)))})
    return pd.DataFrame(rows, columns=["workflow", "length", "n_displays", "switches", "displays"])


def display_coefficient(G: nx.DiGraph, display_of, weight: str = "count") -> tuple[float, pd.DataFrame]:
    """Community coefficient of a display assignment: :math:`\\sum_i V_{ext}(D_i)/V_{int}(D_i)`.

    :math:`V_{int}` is the weight of the transitions between two events of the
    same display and :math:`V_{ext}` the weight of the transitions that leave
    or enter it. A display with a ratio below one is a (weak) community: the
    operator who follows a scenario mostly stays on it.

    Returns the coefficient and the table of the displays (``events``,
    ``internal``, ``external``, ``ratio``). A display without internal
    transitions counts with its external weight.
    """
    f = display_of if callable(display_of) else lambda e: display_of.get(e, "?")
    disp = {n: f(n) for n in G}
    internal, external, size = {}, {}, {}
    for d in disp.values():
        size[d] = size.get(d, 0) + 1
        internal.setdefault(d, 0.0)
        external.setdefault(d, 0.0)
    for a, b, w in G.edges(data=weight, default=1.0):
        if a == b:
            continue
        if disp[a] == disp[b]:
            internal[disp[a]] += w
        else:
            external[disp[a]] += w
            external[disp[b]] += w
    tab = pd.DataFrame({"events": size, "internal": internal, "external": external})
    tab["ratio"] = tab["external"] / tab["internal"].where(tab["internal"] > 0, 1.0)
    tab = tab.sort_values("ratio")
    return float(tab["ratio"].sum()), tab


class DisplayDesigner(BaseEstimator):
    """Propose operator displays from the event scenarios of a log.

    The transition network of the scenarios is partitioned by modularity
    maximisation; a community with more than ``max_events`` events (the
    cognitive limit :math:`C` of a display) is partitioned again, and
    communities with fewer than ``min_events`` events are merged into the
    display they are most strongly connected to.

    Parameters
    ----------
    max_events : int
        Largest number of events on one display.
    min_events : int
    min_count : int
        Transitions seen fewer times are ignored.
    resolution : float
        Resolution of the modularity (larger: more, smaller displays).
    random_state : int

    Attributes
    ----------
    graph_ : networkx.DiGraph
    display_of_ : dict
        Proposed display (``"D1"``, ``"D2"``, ...) of every event, numbered by decreasing traffic.
    displays_ : DataFrame
        ``events``, ``internal``, ``external``, ``ratio`` and ``members``.
    coefficient_ : float

    Examples
    --------
    >>> seqs = [["a", "b", "c"]] * 5 + [["x", "y", "z"]] * 5 + [["c", "x"]]
    >>> d = DisplayDesigner(max_events=3, min_events=1).fit(seqs)
    >>> sorted(sorted(m) for m in d.displays_["members"])
    [['a', 'b', 'c'], ['x', 'y', 'z']]
    """

    def __init__(self, max_events: int = 12, min_events: int = 2, min_count: int = 1, resolution: float = 1.0,
                 random_state: int = 0):
        self.max_events = max_events
        self.min_events = min_events
        self.min_count = min_count
        self.resolution = resolution
        self.random_state = random_state

    def _split(self, U: nx.Graph, nodes, depth: int = 0) -> list[set]:
        sub = U.subgraph(nodes)
        if len(nodes) <= self.max_events or sub.number_of_edges() == 0 or depth > 8:
            return [set(nodes)]
        com = nx.community.louvain_communities(sub, weight="count", resolution=self.resolution * (1 + depth),
                                               seed=self.random_state)
        if len(com) == 1:
            return [set(nodes)]
        out = []
        for c in com:
            out += self._split(U, c, depth + 1)
        return out

    def fit(self, X, y=None):
        G = X if isinstance(X, nx.DiGraph) else transition_graph(X, self.min_count)
        U = nx.Graph()
        U.add_nodes_from(G)
        for a, b, w in G.edges(data="count", default=1.0):
            if a != b:
                U.add_edge(a, b, count=w + (U[a][b]["count"] if U.has_edge(a, b) else 0.0))
        parts = []
        for comp in nx.connected_components(U):
            parts += self._split(U, comp)
        parts = [p for p in parts if p]
        # merge the too small communities into their most connected neighbour
        changed = True
        while changed and len(parts) > 1:
            changed = False
            parts.sort(key=len)
            for i, p in enumerate(parts):
                if len(p) >= self.min_events:
                    continue
                link = [sum(U[a][b]["count"] for a in p for b in U[a] if b in q) if j != i else -1.0
                        for j, q in enumerate(parts)]
                j = int(np.argmax(link))
                if link[j] > 0 and len(parts[j]) + len(p) <= self.max_events:
                    parts[j] |= p
                    parts.pop(i)
                    changed = True
                    break
        traffic = [sum(d for _, d in U.degree(p, weight="count")) for p in parts]
        order = np.argsort(-np.asarray(traffic, dtype=float))
        self.display_of_ = {n: f"D{k + 1}" for k, i in enumerate(order) for n in parts[i]}
        self.graph_ = G
        self.coefficient_, tab = display_coefficient(G, self.display_of_)
        members = {}
        for n, d in self.display_of_.items():
            members.setdefault(d, []).append(n)
        tab["members"] = [sorted(members[d], key=str) for d in tab.index]
        self.displays_ = tab
        return self

    def compare(self, existing, workflows=None) -> pd.DataFrame:
        """Existing against proposed assignment: displays, coefficient and, with workflows, displays per workflow."""
        ce, te = display_coefficient(self.graph_, existing)
        te = te[te.index.isin({existing(n) if callable(existing) else existing.get(n, "?") for n in self.graph_})]
        rows = {"n_displays": [len(te), len(self.displays_)],
                "largest_display": [int(te["events"].max()), int(self.displays_["events"].max())],
                "community_coefficient": [ce, self.coefficient_],
                "mean_ratio": [te["ratio"].mean(), self.displays_["ratio"].mean()],
                "internal_share": [te["internal"].sum() / max(te["internal"].sum() + te["external"].sum() / 2, 1e-12),
                                   self.displays_["internal"].sum() / max(
                                       self.displays_["internal"].sum() + self.displays_["external"].sum() / 2, 1e-12)]}
        if workflows is not None:
            we, wp = workflow_displays(workflows, existing), workflow_displays(workflows, self.display_of_)
            rows["displays_per_workflow"] = [we["n_displays"].mean(), wp["n_displays"].mean()]
            rows["switches_per_workflow"] = [we["switches"].mean(), wp["switches"].mean()]
            rows["workflows_on_one_display"] = [(we["n_displays"] == 1).mean(), (wp["n_displays"] == 1).mean()]
        return pd.DataFrame(rows, index=["existing", "proposed"]).T
