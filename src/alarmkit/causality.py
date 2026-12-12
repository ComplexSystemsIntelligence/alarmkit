"""Causality and the propagation of abnormalities between alarms and plant units.

Two families of measures are provided:

* **order-based** measures from the temporal order of activations: the
  *dependency* measure of heuristic process mining and the *directionality*
  measure (difference of transition confidences) of Dörgő, Varga & Abonyi
  (IEEE Access 2018; thesis ch. 5). They need only the A&E log and give a
  weighted directed *propagation network*, whose PageRank marks the ending
  and whose betweenness marks the central elements of alarm cascades;
* **information-theoretic** transfer entropy of binary alarm sequences (Hu et
  al., 2016), with shuffle surrogates for significance.

At a higher level of the plant hierarchy (production units, areas) the same
measures show how a malfunction spills over the plant.
"""

from __future__ import annotations

from collections import Counter

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from .log import AlarmLog, as_episodes, to_timedelta

__all__ = ["follow_counts", "dependency", "directionality", "PropagationNetwork", "transfer_entropy",
           "transfer_entropy_matrix", "granger_causality", "granger_matrix"]


def follow_counts(data, window="60s", level_map=None, distinct: bool = True) -> tuple[Counter, Counter]:
    """Counts of ordered pairs ``a ⇒ b``: ``b`` is activated after ``a`` within ``window``.

    Parameters
    ----------
    data : AlarmLog or EpisodeSet
        With an :class:`EpisodeSet` pairs never cross episode boundaries.
    level_map : callable, optional
        Maps a state to a node (e.g. its production unit); pairs inside the
        same node are kept (self-loops).
    distinct : bool
        Count each following node at most once per preceding activation, so
        that chattering does not inflate the counts.

    Returns
    -------
    pairs : Counter
        ``(a, b) -> count``.
    singles : Counter
        ``a -> number of activations``.
    """
    w = to_timedelta(window).total_seconds()
    if isinstance(data, AlarmLog):
        df = data.alarms_only().to_frame()
        eps = [(df["alarm"].tolist(), ((df["start"] - df["start"].min()).dt.total_seconds()).to_numpy())]
    else:
        eps = [(e.states, e.offsets()) for e in as_episodes(data)]
    pairs, singles = Counter(), Counter()
    f = level_map or (lambda s: s)
    for states, t in eps:
        nodes = [f(s) for s in states]
        n = len(nodes)
        for i in range(n):
            singles[nodes[i]] += 1
            j = i + 1
            seen = set()
            while j < n and t[j] - t[i] <= w:
                b = nodes[j]
                if not distinct or b not in seen:
                    pairs[(nodes[i], b)] += 1
                    seen.add(b)
                j += 1
    return pairs, singles


def dependency(pairs: Counter, a, b) -> float:
    """Dependency measure of heuristic process mining (thesis eq. 5.3).

    .. math:: \\delta(a\\Rightarrow b)=\\frac{|a\\Rightarrow b|-|b\\Rightarrow a|}{|a\\Rightarrow b|+|b\\Rightarrow a|+1}

    >>> from collections import Counter
    >>> round(dependency(Counter({("a", "b"): 100, ("b", "a"): 5}), "a", "b"), 3)
    0.896
    """
    ab, ba = pairs.get((a, b), 0), pairs.get((b, a), 0)
    return (ab - ba) / (ab + ba + 1)


def directionality(pairs: Counter, singles: Counter, a, b) -> float:
    """Difference of the transition confidences in the two directions (thesis eq. 5.4).

    .. math:: \\rho(a\\Rightarrow b)=\\mathrm{conf}(a\\Rightarrow b)-\\mathrm{conf}(b\\Rightarrow a),
              \\quad \\mathrm{conf}(a\\Rightarrow b)=\\frac{|a\\Rightarrow b|}{|a|}
    """
    ca = pairs.get((a, b), 0) / singles[a] if singles.get(a) else 0.0
    cb = pairs.get((b, a), 0) / singles[b] if singles.get(b) else 0.0
    return ca - cb


class PropagationNetwork(BaseEstimator):
    """Directed network of how alarms (or plant units) follow each other.

    Parameters
    ----------
    window : time-like
        Pairs are counted when the second activation follows the first within
        ``window`` (thesis: 60 s for the delayed coker).
    hierarchy : PlantHierarchy, optional
        Together with ``level`` builds the network of production units or areas.
    level : str, optional
    min_count : int
        Minimum number of occurrences of an edge.
    min_confidence : float
        Minimum transition confidence of an edge.
    min_lift : float
        Minimum ratio of the confidence to its value under independence,
        :math:`1-\\exp(-n_b w/T)` (the chance that some activation of ``b``
        falls into a window of length :math:`w` when its :math:`n_b`
        activations are spread at random over the time :math:`T`). Frequent
        alarms follow everything by chance; the lift removes these edges.
    self_loops : bool
        Keep edges inside a node (useful at higher hierarchy levels).

    Attributes
    ----------
    graph_ : networkx.DiGraph
        Edge attributes ``count``, ``confidence``, ``dependency``,
        ``directionality``, ``weight`` (= confidence).
    edges_ : DataFrame
    """

    def __init__(self, window="60s", hierarchy=None, level: str | None = None, min_count: int = 3,
                 min_confidence: float = 0.05, min_lift: float = 1.0, self_loops: bool = False,
                 net_direction: bool = True):
        self.window = window
        self.hierarchy = hierarchy
        self.level = level
        self.min_count = min_count
        self.min_confidence = min_confidence
        self.min_lift = min_lift
        self.self_loops = self_loops
        self.net_direction = net_direction

    def fit(self, X, y=None):
        lm = None
        if self.hierarchy is not None and self.level is not None:
            lm = lambda s: self.hierarchy.of(s, self.level)  # noqa: E731
        pairs, singles = follow_counts(X, self.window, level_map=lm)
        w = to_timedelta(self.window).total_seconds()
        if isinstance(X, AlarmLog):
            T = max(X.span.total_seconds(), w)
        else:
            T = max(sum(e.duration + w for e in as_episodes(X)), w)
        self.span_ = T
        rows = []
        for (a, b), c in pairs.items():
            if a == b and not self.self_loops:
                continue
            conf = c / singles[a] if singles[a] else 0.0
            chance = 1.0 - np.exp(-singles[b] * w / T)
            lift = conf / chance if chance > 0 else np.inf
            if c < self.min_count or conf < self.min_confidence or lift < self.min_lift:
                continue
            dep = dependency(pairs, a, b)
            rho = directionality(pairs, singles, a, b)
            if self.net_direction and a != b and rho < 0:
                continue  # keep only the dominant direction of a pair
            rows.append({"source": a, "target": b, "count": c, "confidence": conf, "lift": lift, "dependency": dep,
                         "directionality": rho})
        self.edges_ = pd.DataFrame(rows, columns=["source", "target", "count", "confidence", "lift", "dependency",
                                                  "directionality"]).sort_values("confidence", ascending=False)
        G = nx.DiGraph()
        for n, c in singles.items():
            G.add_node(n, count=c)
        for _, r in self.edges_.iterrows():
            G.add_edge(r["source"], r["target"], count=int(r["count"]), confidence=float(r["confidence"]),
                       lift=float(r["lift"]), dependency=float(r["dependency"]),
                       directionality=float(r["directionality"]), weight=float(r["confidence"]))
        self.graph_ = G
        self.singles_ = singles
        self.pairs_ = pairs
        return self

    def centrality(self) -> pd.DataFrame:
        """PageRank (ending elements), betweenness (central elements), in/out strength."""
        G = self.graph_
        H = G.copy()
        H.remove_edges_from(nx.selfloop_edges(H))
        pr = nx.pagerank(H, weight="weight") if H.number_of_edges() else {n: 1 / max(len(H), 1) for n in H}
        dist = nx.DiGraph()
        dist.add_nodes_from(H.nodes)
        for a, b, d in H.edges(data=True):
            dist.add_edge(a, b, d=1.0 - d["weight"] + 1e-6)
        bt = nx.betweenness_centrality(dist, weight="d")
        out = pd.DataFrame({"pagerank": pr, "betweenness": bt,
                            "out_strength": dict(H.out_degree(weight="weight")),
                            "in_strength": dict(H.in_degree(weight="weight")),
                            "count": dict(G.nodes(data="count"))})
        out["source_score"] = out["out_strength"] - out["in_strength"]
        return out.sort_values("pagerank", ascending=False)

    def root_candidates(self, k: int = 5) -> pd.DataFrame:
        """Nodes that mostly start cascades (high out-, low in-strength)."""
        return self.centrality().sort_values("source_score", ascending=False).head(k)

    def matrix(self, measure: str = "confidence") -> pd.DataFrame:
        """Square matrix of an edge measure (for heat maps)."""
        nodes = sorted(self.singles_)
        M = pd.DataFrame(0.0, index=nodes, columns=nodes)
        for (a, b), c in self.pairs_.items():
            if measure == "count":
                M.at[a, b] = c
            elif measure == "confidence":
                M.at[a, b] = c / self.singles_[a]
            elif measure == "dependency":
                M.at[a, b] = dependency(self.pairs_, a, b)
                M.at[b, a] = dependency(self.pairs_, b, a)
            elif measure == "directionality":
                M.at[a, b] = directionality(self.pairs_, self.singles_, a, b)
                M.at[b, a] = directionality(self.pairs_, self.singles_, b, a)
        return M


# ----------------------------------------------------------------------- transfer entropy
def transfer_entropy(x, y, k: int = 1, lag: int = 1) -> float:
    """Transfer entropy from binary sequence ``x`` to ``y`` in bits.

    .. math:: T_{x\\to y}=\\sum p(y_{t+1},\\mathbf{y}_t^{(k)},x_{t+1-\\ell})
              \\log_2\\frac{p(y_{t+1}\\mid \\mathbf{y}_t^{(k)},x_{t+1-\\ell})}{p(y_{t+1}\\mid \\mathbf{y}_t^{(k)})}

    with :math:`k` past values of ``y`` and the value of ``x`` lagged by
    :math:`\\ell` samples.

    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> x = rng.integers(0, 2, 5000); y = np.r_[0, x[:-1]]
    >>> transfer_entropy(x, y) > 0.9 > transfer_entropy(y, x)
    True
    """
    x = np.asarray(x).astype(int)
    y = np.asarray(y).astype(int)
    n = len(y)
    start = max(k, lag)
    if n - start < 2:
        return 0.0
    hist = np.zeros(n - start, dtype=int)
    for i in range(k):
        hist = hist * 2 + y[start - 1 - i: n - 1 - i]
    yn = y[start:]
    xl = x[start - lag: n - lag]
    key3 = (hist * 2 + xl) * 2 + yn
    key2y = hist * 2 + yn
    keyhx = hist * 2 + xl
    c3 = Counter(key3.tolist())
    c2y = Counter(key2y.tolist())
    chx = Counter(keyhx.tolist())
    ch = Counter(hist.tolist())
    N = len(yn)
    te = 0.0
    for kk, c in c3.items():
        yv = kk & 1
        hx = kk >> 1
        h = hx >> 1
        p3 = c / N
        p_y_given_hx = c / chx[hx]
        p_y_given_h = c2y[h * 2 + yv] / ch[h]
        te += p3 * np.log2(p_y_given_hx / p_y_given_h)
    return float(max(te, 0.0))


def transfer_entropy_matrix(log: AlarmLog, alarms=None, *, freq="10s", mode: str = "active", k: int = 1,
                            lag: int = 1, n_surrogates: int = 0, min_count: int = 5,
                            random_state: int | None = 0) -> pd.DataFrame:
    """Transfer entropy between all pairs of alarms (long table).

    With ``n_surrogates > 0`` the source sequence is circularly shifted at
    random to estimate the distribution under independence; ``p_value`` is the
    share of surrogates with at least the observed value.
    """
    a_log = log.alarms_only()
    if alarms is None:
        vc = a_log.to_frame()["alarm"].value_counts()
        alarms = sorted(vc[vc >= min_count].index)
    B = a_log.to_binary(freq, mode=mode, alarms=alarms, default_duration=freq)
    rng = np.random.default_rng(random_state)
    rows = []
    for a in alarms:
        for b in alarms:
            if a == b:
                continue
            x, y = B[a].to_numpy(), B[b].to_numpy()
            te = transfer_entropy(x, y, k=k, lag=lag)
            row = {"source": a, "target": b, "te": te}
            if n_surrogates:
                sur = [transfer_entropy(np.roll(x, rng.integers(len(x) // 10, len(x) - len(x) // 10)), y, k, lag)
                       for _ in range(n_surrogates)]
                row["p_value"] = (1 + sum(s >= te for s in sur)) / (1 + n_surrogates)
            rows.append(row)
    return pd.DataFrame(rows).sort_values("te", ascending=False).reset_index(drop=True)



def granger_causality(x, y, order: int = 2) -> tuple[float, float]:
    """Does the past of ``x`` improve the linear prediction of ``y``? (Granger causality.)

    Two autoregressive models of ``y`` are fitted by least squares, one with
    ``order`` lags of ``y`` only and one with the lags of ``x`` added; the
    F-test of the reduction of the residual sum of squares gives the
    statistic and its p-value. On process measurements it is the classical
    linear counterpart of transfer entropy for finding the direction in which
    a disturbance propagates (Yang et al., 2014).

    Returns ``(F, p_value)``.

    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> x = rng.normal(size=500)
    >>> y = np.r_[0, 0.8 * x[:-1]] + 0.1 * rng.normal(size=500)
    >>> granger_causality(x, y)[1] < 0.01, granger_causality(y, x)[1] > 0.01
    (True, True)
    """
    from scipy import stats

    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(y) - order
    if n <= 3 * order + 1:
        return 0.0, 1.0
    Y = y[order:]
    lags_y = np.column_stack([y[order - k:len(y) - k] for k in range(1, order + 1)])
    lags_x = np.column_stack([x[order - k:len(x) - k] for k in range(1, order + 1)])
    A0 = np.column_stack([np.ones(n), lags_y])
    A1 = np.column_stack([A0, lags_x])
    r0 = Y - A0 @ np.linalg.lstsq(A0, Y, rcond=None)[0]
    r1 = Y - A1 @ np.linalg.lstsq(A1, Y, rcond=None)[0]
    rss0, rss1 = float(r0 @ r0), float(r1 @ r1)
    dof = n - A1.shape[1]
    if rss1 <= 0 or dof <= 0:
        return 0.0, 1.0
    F = max((rss0 - rss1) / order / (rss1 / dof), 0.0)
    return float(F), float(stats.f.sf(F, order, dof))


def granger_matrix(X: pd.DataFrame, order: int = 2, step: int = 1, alpha: float = 0.01) -> pd.DataFrame:
    """Pairwise Granger causality of process variables.

    Returns a long table (``source``, ``target``, ``F``, ``p_value``,
    ``significant`` after a Bonferroni correction at level ``alpha``), sorted
    by ``F``. ``step`` subsamples the series (use a sampling time close to the
    dominant time constants of the process).
    """
    Z = X.iloc[::step]
    Z = (Z - Z.mean()) / Z.std().replace(0, 1.0)
    cols = list(Z.columns)
    rows = []
    for a in cols:
        for b in cols:
            if a != b:
                F, p = granger_causality(Z[a].to_numpy(), Z[b].to_numpy(), order)
                rows.append({"source": a, "target": b, "F": F, "p_value": p})
    out = pd.DataFrame(rows).sort_values("F", ascending=False).reset_index(drop=True)
    out["significant"] = out["p_value"] < alpha / max(len(out), 1)
    return out
