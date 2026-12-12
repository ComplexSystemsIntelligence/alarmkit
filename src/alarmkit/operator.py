"""The operator's side: actionability, responses, alarm–action process maps and recommendations.

An alarm should require a response. The share of alarms followed by an
operator action (actionability, thesis ch. 2), the acknowledgement times and
the process map of alarms and actions (Dörgő et al. 2018; Bántay, Dörgő &
Abonyi, Complexity 2022) measure the quality of an alarm system from the
operator's side and turn the recorded behaviour of experienced operators into
recommendations for the next situation.
"""

from __future__ import annotations

from collections import Counter, defaultdict

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from .log import AlarmLog, to_timedelta

__all__ = ["actionability", "response_times", "operator_load", "process_map", "ActionRecommender",
           "handover_summary", "process_model_metrics"]


def actionability(log: AlarmLog, window="60s", same_console: bool = False) -> dict:
    """Share of alarms followed by an operator action within ``window`` (thesis ch. 2.3.8).

    Returns
    -------
    dict
        ``overall`` share and ``per_alarm`` (DataFrame: alarm, count,
        actioned, share). The value compares the same plant before and after a
        change; it is not a cross-plant benchmark because actions outside the
        control system are not logged.

    >>> import pandas as pd
    >>> log = AlarmLog(pd.DataFrame({"alarm": ["T.HI", "OP1", "P.LO"], "start": [0, 30, 500],
    ...                              "kind": ["alarm", "action", "alarm"]}))
    >>> actionability(log)["overall"]
    0.5
    """
    df = log.to_frame()
    al = df[df["kind"].isin(["alarm", "warning"])]
    ac = df[df["kind"] == "action"]
    w = to_timedelta(window).to_timedelta64()
    if len(al) == 0:
        return {"overall": np.nan, "per_alarm": pd.DataFrame(columns=["alarm", "count", "actioned", "share"])}
    flags = np.zeros(len(al), dtype=bool)
    if len(ac):
        if same_console and "console" in df:
            for con, g in al.groupby("console"):
                at = np.sort(ac.loc[ac["console"] == con, "start"].to_numpy())
                t = g["start"].to_numpy()
                k = np.searchsorted(at, t, side="left")
                ok = k < len(at)
                f = np.zeros(len(t), dtype=bool)
                f[ok] = at[k[ok]] - t[ok] <= w
                flags[al.index.get_indexer(g.index)] = f
        else:
            at = np.sort(ac["start"].to_numpy())
            t = al["start"].to_numpy()
            k = np.searchsorted(at, t, side="left")
            ok = k < len(at)
            flags[ok] = at[k[ok]] - t[ok] <= w
    tab = pd.DataFrame({"alarm": al["alarm"].to_numpy(), "actioned": flags})
    per = tab.groupby("alarm")["actioned"].agg(["size", "sum"]).rename(columns={"size": "count", "sum": "actioned"})
    per["share"] = per["actioned"] / per["count"]
    return {"overall": float(flags.mean()), "per_alarm": per.sort_values("count", ascending=False).reset_index()}


def response_times(log: AlarmLog) -> pd.DataFrame:
    """Acknowledgement delay and time to return to normal of each annunciation (s)."""
    df = log.alarms_only().to_frame()
    out = pd.DataFrame({"alarm": df["alarm"], "start": df["start"],
                        "ack_s": (df["ack"] - df["start"]).dt.total_seconds() if "ack" in df else np.nan,
                        "rtn_s": (df["end"] - df["start"]).dt.total_seconds()})
    out["rtn_before_ack"] = out["rtn_s"] < out["ack_s"]
    return out


def operator_load(log: AlarmLog, by: str = "console", freq="10min") -> pd.DataFrame:
    """Annunciated alarms per operator position and time bin."""
    from .kpi import alarm_rate

    if by not in log.columns:
        return alarm_rate(log, freq).to_frame("all")
    return alarm_rate(log, freq, by=by)


def process_map(data, window="5min", min_count: int = 3, kinds=("alarm", "warning", "action")) -> dict:
    """Directly-follows map of alarms and operator actions (heuristic process mining).

    Within each trace (or the whole log) every event is linked to the next
    event that follows within ``window``. The dependency measure
    :math:`(|a\\to b|-|b\\to a|)/(|a\\to b|+|b\\to a|+1)` separates real causal
    order from coincidence.

    Returns
    -------
    dict with ``edges`` (DataFrame: source, target, count, dependency,
    source_kind, target_kind) and ``graph`` (networkx.DiGraph).
    """
    if isinstance(data, AlarmLog):
        df = data.to_frame()
        df = df[df["kind"].isin(kinds)]
        groups = [g for _, g in df.groupby("trace")] if "trace" in df else [df]
    else:
        groups = [pd.DataFrame({"alarm": e.states, "start": e.times,
                                "kind": ["action" if str(s).startswith(("O", "OP")) else "alarm" for s in e.states]})
                  for e in data]
    w = to_timedelta(window)
    df_counts = Counter()
    kind_of = {}
    for g in groups:
        g = g.sort_values("start")
        a, t, k = g["alarm"].tolist(), g["start"].tolist(), g["kind"].tolist()
        for i in range(len(a)):
            kind_of[a[i]] = k[i]
            if i + 1 < len(a) and t[i + 1] - t[i] <= w:
                df_counts[(a[i], a[i + 1])] += 1
    rows = []
    for (s, t_), c in df_counts.items():
        if c < min_count or s == t_:
            continue
        rev = df_counts.get((t_, s), 0)
        rows.append({"source": s, "target": t_, "count": c, "dependency": (c - rev) / (c + rev + 1),
                     "source_kind": kind_of.get(s), "target_kind": kind_of.get(t_)})
    edges = pd.DataFrame(rows, columns=["source", "target", "count", "dependency", "source_kind", "target_kind"]) \
        .sort_values("count", ascending=False).reset_index(drop=True)
    G = nx.DiGraph()
    for r in edges.itertuples():
        G.add_node(r.source, kind=r.source_kind)
        G.add_node(r.target, kind=r.target_kind)
        G.add_edge(r.source, r.target, count=r.count, dependency=r.dependency)
    return {"edges": edges, "graph": G}


class ActionRecommender(BaseEstimator):
    """Recommend operator actions from the alarms of the recent past.

    For every recorded action the alarms annunciated in the preceding
    ``window`` form its context; a naive Bayes model over these contexts
    estimates :math:`P(\\text{action}\\mid\\text{recent alarms})`. Asked with the
    current alarms, it returns the actions that experienced operators took in
    similar situations, with the number of past cases behind each.

    Parameters
    ----------
    window : time-like
    alpha : float
        Laplace smoothing.
    """

    def __init__(self, window="15min", alpha: float = 0.5):
        self.window = window
        self.alpha = alpha

    def contexts(self, log: AlarmLog) -> tuple[list[list[str]], list[str], pd.DatetimeIndex]:
        df = log.to_frame()
        al = df[df["kind"].isin(["alarm", "warning"])]
        ac = df[df["kind"] == "action"]
        w = to_timedelta(self.window)
        at = al["start"].to_numpy()
        names = al["alarm"].to_numpy()
        X, y, times = [], [], []
        for t, a in zip(ac["start"], ac["alarm"]):
            i0 = np.searchsorted(at, (t - w).to_datetime64(), side="left")
            i1 = np.searchsorted(at, t.to_datetime64(), side="right")
            X.append(list(names[i0:i1]))
            y.append(a)
            times.append(t)
        return X, y, pd.DatetimeIndex(times)

    def fit(self, X, y=None):
        """Fit on an :class:`AlarmLog` with actions, or on (contexts, actions)."""
        if isinstance(X, AlarmLog):
            X, y, _ = self.contexts(X)
        self.prior_ = Counter(y)
        self.cond_ = defaultdict(Counter)
        for ctx, a in zip(X, y):
            for al in set(ctx):
                self.cond_[a][al] += 1
        self.vocab_ = sorted({al for ctx in X for al in ctx})
        self.classes_ = np.array(sorted(self.prior_), dtype=object)
        self.n_ = len(y)
        return self

    def _log_post(self, ctx) -> np.ndarray:
        ctx = set(ctx)
        out = []
        for a in self.classes_:
            n_a = self.prior_[a]
            lp = np.log(n_a / self.n_)
            for al in self.vocab_:
                p = (self.cond_[a][al] + self.alpha) / (n_a + 2 * self.alpha)
                lp += np.log(p) if al in ctx else np.log(1 - p)
            out.append(lp)
        return np.array(out)

    def predict_proba(self, X) -> np.ndarray:
        P = []
        for ctx in X:
            lp = self._log_post(ctx)
            p = np.exp(lp - lp.max())
            P.append(p / p.sum())
        return np.vstack(P)

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def recommend(self, recent_alarms, k: int = 3) -> pd.DataFrame:
        """Top-``k`` actions for the current alarms, with probability and number of past cases."""
        p = self.predict_proba([list(recent_alarms)])[0]
        idx = np.argsort(-p)[:k]
        return pd.DataFrame({"action": self.classes_[idx], "probability": p[idx],
                             "past_cases": [self.prior_[a] for a in self.classes_[idx]]})


def handover_summary(log: AlarmLog, start=None, end=None, top: int = 5) -> dict:
    """Facts of a shift for the handover: load, top alarms, floods, standing alarms, actions."""
    from .floods import detect_floods
    from .kpi import annunciated

    sub = log.filter(start=start, end=end) if (start is not None or end is not None) else log
    a = annunciated(sub).to_frame()
    end_t = pd.Timestamp(end) if end is not None else sub.end_time
    full = log.alarms_only().to_frame()
    standing = full[(full["start"] <= end_t) & ((full["end"].isna()) | (full["end"] > end_t))]
    fl = detect_floods(sub) if len(a) else pd.DataFrame()
    return {
        "period": [str(sub.start_time), str(end_t)],
        "n_alarms": int(len(a)),
        "top_alarms": a["alarm"].value_counts().head(top).to_dict(),
        "n_floods": int(len(fl)),
        "floods": [{"start": str(r.start), "n_alarms": int(r.n_alarms), "first_alarm": r.first_alarm}
                   for r in fl.itertuples()] if len(fl) else [],
        "standing_at_end": sorted(standing["alarm"].unique().tolist()),
        "actions": sub.actions().to_frame()["alarm"].value_counts().to_dict(),
    }


def process_model_metrics(graph, sequences=None) -> dict:
    """Structural measures of a process map: is it a readable model or a "spaghetti"?

    The network measures that Bántay & Abonyi (2023) use to compare the
    process models of sub-logs: number of events and transitions,
    ``density``, ``flow_hierarchy`` (share of transitions that are on no
    cycle: 1 for a strictly ordered process), ``global_efficiency`` (mean
    inverse path length), and, with the ``sequences`` the model was mined
    from, the ``definitive_index`` :math:`1-E_q/E_P`, where
    :math:`E_P=n(n-1)` is the number of ordered event pairs and :math:`E_q`
    the number of pairs that never occur in the same trace. An index of one
    means that every event co-occurs with every other: the sub-log describes
    one scenario.
    """
    G = graph["graph"] if isinstance(graph, dict) else graph
    n = G.number_of_nodes()
    out = {"events": n, "transitions": G.number_of_edges(), "density": nx.density(G) if n > 1 else 0.0,
           "flow_hierarchy": nx.flow_hierarchy(G) if G.number_of_edges() else 1.0,
           "global_efficiency": nx.global_efficiency(G.to_undirected()) if n > 1 else 0.0}
    if sequences is not None:
        from .log import as_sequences

        sets = [set(s) for s in as_sequences(sequences)]
        ev = sorted({a for s in sets for a in s}, key=str)
        idx = {a: i for i, a in enumerate(ev)}
        co = np.zeros((len(ev), len(ev)), dtype=bool)
        for s in sets:
            ii = [idx[a] for a in s]
            co[np.ix_(ii, ii)] = True
        m = len(ev)
        out["definitive_index"] = float((co.sum() - m) / (m * (m - 1))) if m > 1 else 1.0
    return out
