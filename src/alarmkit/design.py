"""Design of informative alarms.

Three views of alarm design are implemented:

* **univariate limits, deadbands and delay-timers** judged by the false alarm
  rate (FAR), missed alarm rate (MAR) and expected detection delay (EDD),
  computed analytically with Markov chains (Adnan, Izadi & Chen, 2011) or
  empirically on recorded data;
* **classification-based limits**: a decision tree that separates normal
  operation from the faults chooses *which* variables to alarm and *where* to
  put the limits in one step (Dörgő, Palazoglu & Abonyi, PSEP 2021);
* **multivariate and state-based alarms**: PCA-based :math:`T^2`/:math:`Q`
  alarms and limits that follow the operating mode.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.tree import DecisionTreeClassifier, export_text

from .config import MasterAlarmDatabase
from .log import AlarmLog, _runs, alarm_state

__all__ = ["far_mar", "roc_table", "optimal_limit", "markov_performance", "evaluate_alarm", "design_alarm",
           "detection_delays", "filter_signal", "AlarmLimitTree", "PCAAlarm", "ModeBasedLimits"]


def far_mar(normal, abnormal, limit: float, high: bool = True) -> tuple[float, float]:
    """Empirical false and missed alarm rate of a plain limit.

    .. math:: \\mathrm{FAR}=\\int_{x_{tp}}^{\\infty} q(x)\\,dx,\\qquad
              \\mathrm{MAR}=\\int_{-\\infty}^{x_{tp}} p(x)\\,dx

    with :math:`q` and :math:`p` the densities in normal and abnormal
    operation (thesis eqs. 2.1–2.2), estimated by the sample fractions.

    >>> far_mar([0, 1, 2, 3], [2, 4, 5, 6], 2.5)
    (0.25, 0.25)
    """
    n, a = np.asarray(normal, float), np.asarray(abnormal, float)
    if high:
        return float(np.mean(n > limit)), float(np.mean(a <= limit))
    return float(np.mean(n < limit)), float(np.mean(a >= limit))


def roc_table(normal, abnormal, high: bool = True, n_points: int = 200) -> pd.DataFrame:
    """FAR and MAR over a range of limits (the ROC curve of an alarm)."""
    n, a = np.asarray(normal, float), np.asarray(abnormal, float)
    lo, hi = np.nanmin(np.r_[n, a]), np.nanmax(np.r_[n, a])
    rows = []
    for lim in np.linspace(lo, hi, n_points):
        f, m = far_mar(n, a, lim, high)
        rows.append({"limit": lim, "far": f, "mar": m, "tpr": 1 - m})
    return pd.DataFrame(rows)


def optimal_limit(normal, abnormal, high: bool = True, weight: float = 0.5, n_points: int = 400) -> float:
    """Limit minimising ``weight * FAR + (1 - weight) * MAR``."""
    t = roc_table(normal, abnormal, high, n_points)
    cost = weight * t["far"] + (1 - weight) * t["mar"]
    return float(t["limit"].iloc[int(np.argmin(cost.to_numpy()))])


def filter_signal(x, kind: str = "ma", n: int = 5):
    """Causal filter of a process signal before the alarm limit is applied.

    Filtering reduces the overlap of the normal and abnormal distributions and
    with it both the false and the missed alarm rates, at the price of a
    detection delay, like a delay-timer but acting on the signal (Izadi et
    al., 2009). ``kind``: ``"ma"`` (moving average of ``n`` samples), ``"ewma"``
    (exponentially weighted, :math:`\\lambda=2/(n+1)`) or ``"median"``.

    >>> filter_signal([0, 0, 3, 0, 0], "median", 3).tolist()
    [0.0, 0.0, 0.0, 0.0, 0.0]
    """
    s = pd.Series(np.asarray(x, float))
    if kind == "ma":
        out = s.rolling(n, min_periods=1).mean()
    elif kind == "ewma":
        out = s.ewm(span=n, adjust=False).mean()
    elif kind == "median":
        out = s.rolling(n, min_periods=1).median()
    else:
        raise ValueError("kind must be 'ma', 'ewma' or 'median'")
    return out.to_numpy()


def _chain(p_set: float, p_reset: float, n_on: int, n_off: int) -> np.ndarray:
    """Transition matrix of the alarm with on/off delay-timers and hysteresis.

    States 0..n_on-1: no alarm, with k consecutive samples beyond the limit;
    states n_on..n_on+n_off-1: alarm, with k consecutive samples inside the
    deadband-shifted limit.
    """
    N = n_on + n_off
    P = np.zeros((N, N))
    for k in range(n_on):
        nxt = k + 1
        P[k, nxt if nxt < n_on else n_on] += p_set
        P[k, 0] += 1 - p_set
    for k in range(n_off):
        s = n_on + k
        nxt = k + 1
        P[s, 0 if nxt >= n_off else s + 1] += p_reset
        P[s, n_on] += 1 - p_reset
    return P


def markov_performance(p_set_normal: float, p_reset_normal: float, p_set_abnormal: float, p_reset_abnormal: float,
                       on_delay: int = 1, off_delay: int = 1) -> dict:
    """FAR, MAR and EDD of an alarm with deadband and delay-timers (Markov chain).

    The samples are assumed independent. ``p_set`` is the probability that a
    sample is beyond the limit, ``p_reset`` that it is inside the
    deadband-shifted limit, in normal and abnormal operation.

    Returns
    -------
    dict
        ``far`` (stationary probability of the alarm state in normal
        operation), ``mar`` (of the no-alarm state in abnormal operation) and
        ``edd`` (expected number of samples from the onset of the abnormality to
        the alarm, starting from the no-alarm state).

    >>> r = markov_performance(0.05, 0.95, 0.9, 0.1, on_delay=1, off_delay=1)
    >>> round(r["far"], 3), round(r["edd"], 3)
    (0.05, 1.111)
    """
    def stationary(P):
        w, v = np.linalg.eig(P.T)
        i = int(np.argmin(np.abs(w - 1)))
        pi = np.real(v[:, i])
        return pi / pi.sum()

    Pn = _chain(p_set_normal, p_reset_normal, on_delay, off_delay)
    Pa = _chain(p_set_abnormal, p_reset_abnormal, on_delay, off_delay)
    pin, pia = stationary(Pn), stationary(Pa)
    far = float(pin[on_delay:].sum())
    mar = float(pia[:on_delay].sum())
    # expected hitting time of the alarm states from state 0 under abnormal operation
    Q = Pa[:on_delay, :on_delay]
    try:
        t = np.linalg.solve(np.eye(on_delay) - Q, np.ones(on_delay))
        edd = float(t[0])
    except np.linalg.LinAlgError:
        edd = np.inf
    return {"far": far, "mar": mar, "edd": edd}


def evaluate_alarm(normal, abnormal, limit: float, *, high: bool = True, deadband: float = 0.0,
                   on_delay: int = 1, off_delay: int = 1, method: str = "markov") -> dict:
    """FAR, MAR and EDD of one alarm configuration from recorded data.

    ``method="markov"`` estimates the per-sample probabilities from the data
    and uses :func:`markov_performance`; ``method="empirical"`` runs the alarm
    logic on the recorded sequences (``abnormal`` may be a list of abnormal
    episodes; the delay is measured from each episode start).
    """
    n = np.asarray(normal, float)
    eps = abnormal if isinstance(abnormal, (list, tuple)) and np.ndim(abnormal[0]) == 1 else [abnormal]
    a = np.concatenate([np.asarray(e, float) for e in eps])
    if high:
        ps_n, pr_n = np.mean(n > limit), np.mean(n <= limit - deadband)
        ps_a, pr_a = np.mean(a > limit), np.mean(a <= limit - deadband)
    else:
        ps_n, pr_n = np.mean(n < limit), np.mean(n >= limit + deadband)
        ps_a, pr_a = np.mean(a < limit), np.mean(a >= limit + deadband)
    if method == "markov":
        return markov_performance(ps_n, pr_n, ps_a, pr_a, on_delay, off_delay)
    sn = alarm_state(n, limit, high=high, deadband=deadband, on_delay=on_delay, off_delay=off_delay)
    delays, missed = [], 0
    for e in eps:
        se = alarm_state(np.asarray(e, float), limit, high=high, deadband=deadband, on_delay=on_delay,
                         off_delay=off_delay)
        missed += int(len(se) - se.sum())
        hit = np.flatnonzero(se)
        delays.append(float(hit[0]) if len(hit) else np.nan)
    return {"far": float(sn.mean()), "mar": missed / len(a), "edd": float(np.nanmean(delays)) if delays else np.nan,
            "detected": float(np.mean(~np.isnan(delays)))}


def design_alarm(normal, abnormal, *, high: bool = True, limits=None, deadbands=(0.0,), on_delays=(1,),
                 off_delays=(1,), weights=(1.0, 1.0, 0.0), max_far: float | None = None,
                 max_edd: float | None = None, method: str = "markov") -> pd.DataFrame:
    """Grid search of limit, deadband and delay-timers.

    The cost is ``w_far * FAR + w_mar * MAR + w_edd * EDD`` (``weights``);
    optional constraints on FAR and EDD. Returns all evaluated configurations
    sorted by cost (best first).
    """
    n = np.asarray(normal, float)
    if limits is None:
        a = np.concatenate([np.asarray(e, float) for e in abnormal]) if isinstance(abnormal, list) else np.asarray(abnormal)
        limits = np.quantile(np.r_[n, a], np.linspace(0.5, 0.999, 25)) if high else \
            np.quantile(np.r_[n, a], np.linspace(0.001, 0.5, 25))
    rows = []
    for lim in limits:
        for db in deadbands:
            for on in on_delays:
                for off in off_delays:
                    r = evaluate_alarm(normal, abnormal, lim, high=high, deadband=db, on_delay=on, off_delay=off,
                                       method=method)
                    rows.append({"limit": lim, "deadband": db, "on_delay": on, "off_delay": off, **r})
    df = pd.DataFrame(rows)
    w = weights
    df["cost"] = w[0] * df["far"] + w[1] * df["mar"] + w[2] * df["edd"].replace(np.inf, 1e9)
    if max_far is not None:
        df = df[df["far"] <= max_far]
    if max_edd is not None:
        df = df[df["edd"] <= max_edd]
    return df.sort_values("cost").reset_index(drop=True)


def detection_delays(log: AlarmLog, faults: pd.DataFrame, alarms=None, horizon="30min") -> pd.DataFrame:
    """Delay from each fault onset to the first alarm (of ``alarms``) within ``horizon``.

    ``faults`` needs ``start`` (and optionally ``fault_id``) columns, e.g. the
    ``faults`` table of :class:`~alarmkit.datasets.PlantSimulator`.

    The first alarm in the window counts as the detection even if it has nothing to do with
    the fault: with frequent nuisance alarms a short delay may be a coincidence. Restrict
    ``alarms`` to those related to the fault, and compare with the delays from random start
    times in normal operation.
    """
    a = log.alarms_only() if alarms is None else log.filter(alarms=alarms)
    df = a.to_frame()
    h = pd.Timedelta(horizon)
    rows = []
    for _, f in faults.iterrows():
        m = (df["start"] >= f["start"]) & (df["start"] <= f["start"] + h)
        sub = df[m]
        rows.append({"fault_id": f.get("fault_id", None), "start": f["start"],
                     "first_alarm": sub["alarm"].iloc[0] if len(sub) else None,
                     "delay_s": (sub["start"].iloc[0] - f["start"]).total_seconds() if len(sub) else np.nan,
                     "n_alarms": len(sub)})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------- decision-tree limits
_FEAT = re.compile(r"^(max|min)\((.*)\)$")


def _parse_feature(name: str):
    m = _FEAT.match(str(name))
    return (m.group(1), m.group(2)) if m else (None, str(name))


class AlarmLimitTree(ClassifierMixin, BaseEstimator):
    """Informative alarm limits from a decision tree (thesis, ch. 3).

    The tree is trained to separate normal operation from the faults. Each
    split ``x_k <= kappa`` becomes an alarm limit on ``x_k``; the side of the
    split that holds fewer normal samples is the alarm side (``HI`` when it is
    the ``> kappa`` side). The tree itself is the alarm-based fault
    identification rule: the co-occurrence of the alarms along a path points to
    the fault of the leaf. Features named ``max(v)``/``min(v)`` (from
    :func:`~alarmkit.preprocessing.extrema_dataset` or
    :class:`~alarmkit.preprocessing.MaxMinWindowFeatures`) give ``HI``/``LO``
    limits on ``v``.

    Parameters
    ----------
    max_depth, min_samples_leaf, max_leaf_nodes, criterion, class_weight, random_state
        Passed to :class:`sklearn.tree.DecisionTreeClassifier`.
    normal_label : object
        Label of normal operation.

    Attributes
    ----------
    tree_ : DecisionTreeClassifier
    alarm_limits_ : DataFrame
        ``node``, ``feature``, ``variable``, ``condition``, ``limit``,
        ``samples``, ``normal_share_alarm_side``.
    n_alarms_ : int
        Number of distinct alarms the tree needs.

    Examples
    --------
    >>> import numpy as np, pandas as pd
    >>> rng = np.random.default_rng(0)
    >>> X = pd.DataFrame({"T": np.r_[rng.normal(0, 1, 200), rng.normal(5, 1, 100)],
    ...                   "P": rng.normal(0, 1, 300)})
    >>> y = np.r_[np.zeros(200, int), np.ones(100, int)]
    >>> t = AlarmLimitTree(max_depth=1).fit(X, y)
    >>> t.alarm_limits_[["variable", "condition"]].values.tolist()
    [['T', 'HI']]
    """

    def __init__(self, max_depth: int | None = 5, min_samples_leaf: int = 1, max_leaf_nodes: int | None = None,
                 criterion: str = "gini", class_weight=None, normal_label=0, random_state: int | None = 0):
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.max_leaf_nodes = max_leaf_nodes
        self.criterion = criterion
        self.class_weight = class_weight
        self.normal_label = normal_label
        self.random_state = random_state

    def fit(self, X, y):
        Xd = pd.DataFrame(X)
        self.feature_names_in_ = np.array([str(c) for c in Xd.columns], dtype=object)
        self.tree_ = DecisionTreeClassifier(max_depth=self.max_depth, min_samples_leaf=self.min_samples_leaf,
                                            max_leaf_nodes=self.max_leaf_nodes, criterion=self.criterion,
                                            class_weight=self.class_weight, random_state=self.random_state)
        self.tree_.fit(Xd.to_numpy(dtype=float), np.asarray(y))
        self.classes_ = self.tree_.classes_
        self._extract()
        return self

    def _extract(self):
        t = self.tree_.tree_
        cls = list(self.classes_)
        ni = cls.index(self.normal_label) if self.normal_label in cls else None
        rows = []
        for node in range(t.node_count):
            if t.children_left[node] == t.children_right[node]:
                continue
            f = self.feature_names_in_[t.feature[node]]
            kind, var = _parse_feature(f)
            L, R = t.children_left[node], t.children_right[node]
            vL, vR = t.value[L][0], t.value[R][0]
            shL = vL[ni] / vL.sum() if ni is not None and vL.sum() else 0.5
            shR = vR[ni] / vR.sum() if ni is not None and vR.sum() else 0.5
            if kind == "max":
                cond = "HI"
            elif kind == "min":
                cond = "LO"
            else:
                cond = "HI" if shR <= shL else "LO"
            rows.append({"node": node, "feature": f, "variable": var, "condition": cond,
                         "limit": float(t.threshold[node]), "samples": int(t.n_node_samples[node]),
                         "normal_share_alarm_side": float(shR if cond == "HI" else shL)})
        self.alarm_limits_ = pd.DataFrame(rows, columns=["node", "feature", "variable", "condition", "limit",
                                                         "samples", "normal_share_alarm_side"])
        self.n_alarms_ = int(self.alarm_limits_[["variable", "condition", "limit"]].drop_duplicates().shape[0])

    def predict(self, X):
        return self.tree_.predict(pd.DataFrame(X).to_numpy(dtype=float))

    def predict_proba(self, X):
        return self.tree_.predict_proba(pd.DataFrame(X).to_numpy(dtype=float))

    def rules(self, class_names: dict | None = None) -> str:
        """The tree as readable alarm rules."""
        names = [str((class_names or {}).get(c, c)) for c in self.classes_]
        txt = export_text(self.tree_, feature_names=list(self.feature_names_in_), class_names=names, decimals=2)
        return txt

    def to_mad(self, priority=2, deadband: float = 0.0) -> MasterAlarmDatabase:
        """The designed limits as a master alarm database (one alarm per variable, condition and limit)."""
        lim = self.alarm_limits_.drop_duplicates(["variable", "condition", "limit"])
        rows = []
        for (v, c), g in lim.groupby(["variable", "condition"]):
            for i, (_, r) in enumerate(g.sort_values("limit", ascending=(c == "HI")).iterrows()):
                cond = c if i == 0 else f"{c}{i + 1}"
                rows.append({"tag": v, "condition": cond, "limit": r["limit"], "deadband": deadband,
                             "priority": priority, "consequence": "fault indicator (decision tree)"})
        return MasterAlarmDatabase(pd.DataFrame(rows))

    def identify(self, X_process: pd.DataFrame, window: int) -> np.ndarray:
        """Online fault identification: the tree applied to sliding-window extrema.

        For trees trained on ``max(v)``/``min(v)`` features; ``window`` is the
        length (samples) of the sliding window.
        """
        from .preprocessing import MaxMinWindowFeatures

        F = MaxMinWindowFeatures(window).fit(X_process).transform(X_process)
        names = [f"max({c})" for c in X_process.columns] + [f"min({c})" for c in X_process.columns]
        Fd = pd.DataFrame(F, columns=names)[list(self.feature_names_in_)]
        return self.predict(Fd)


# --------------------------------------------------------------------- multivariate alarms
class PCAAlarm(BaseEstimator):
    """PCA-based multivariate alarm on Hotelling's :math:`T^2` and the :math:`Q` (SPE) statistic.

    Fitted on normal operation; ``predict`` returns 1 where either statistic
    exceeds its control limit (Kondaveeti, Shah & Izadi, 2009 use these
    statistics to generate fewer, more informative alarms).

    Parameters
    ----------
    n_components : int or float
        Number of components, or explained-variance fraction.
    alpha : float
        Confidence level of the control limits.
    """

    def __init__(self, n_components=0.9, alpha: float = 0.99):
        self.n_components = n_components
        self.alpha = alpha

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        self.scale_ = X.std(0, ddof=1)
        self.scale_[self.scale_ == 0] = 1.0
        Z = (X - self.mean_) / self.scale_
        U, s, Vt = np.linalg.svd(Z, full_matrices=False)
        ev = s ** 2 / (len(Z) - 1)
        if isinstance(self.n_components, float) and self.n_components < 1:
            k = int(np.searchsorted(np.cumsum(ev) / ev.sum(), self.n_components) + 1)
        else:
            k = int(self.n_components)
        self.k_ = k
        self.components_ = Vt[:k]
        self.eigenvalues_ = ev
        n = len(Z)
        self.t2_limit_ = k * (n - 1) * (n + 1) / (n * (n - k)) * stats.f.ppf(self.alpha, k, n - k)
        rest = ev[k:]
        if len(rest):
            th1, th2, th3 = rest.sum(), (rest ** 2).sum(), (rest ** 3).sum()
            h0 = 1 - 2 * th1 * th3 / (3 * th2 ** 2)
            ca = stats.norm.ppf(self.alpha)
            self.q_limit_ = th1 * (ca * np.sqrt(2 * th2 * h0 ** 2) / th1 + 1 + th2 * h0 * (h0 - 1) / th1 ** 2) ** (1 / h0)
        else:
            self.q_limit_ = np.inf
        return self

    def statistics(self, X) -> pd.DataFrame:
        Z = (np.asarray(X, float) - self.mean_) / self.scale_
        T = Z @ self.components_.T
        t2 = np.sum(T ** 2 / self.eigenvalues_[: self.k_], axis=1)
        E = Z - T @ self.components_
        q = np.sum(E ** 2, axis=1)
        idx = X.index if isinstance(X, pd.DataFrame) else None
        return pd.DataFrame({"T2": t2, "Q": q}, index=idx)

    def predict(self, X) -> np.ndarray:
        s = self.statistics(X)
        return ((s["T2"] > self.t2_limit_) | (s["Q"] > self.q_limit_)).to_numpy().astype(int)

    def contributions(self, X) -> np.ndarray:
        """Squared residual contribution of each variable to :math:`Q`."""
        Z = (np.asarray(X, float) - self.mean_) / self.scale_
        E = Z - (Z @ self.components_.T) @ self.components_
        return E ** 2

    def to_log(self, X: pd.DataFrame, name: str = "PCA", on_delay: int = 1, off_delay: int = 1) -> AlarmLog:
        """Annunciations of the T²/Q alarms (with delay-timers) as an :class:`AlarmLog`."""
        s = self.statistics(X)
        rows = []
        for stat, lim in (("T2", self.t2_limit_), ("Q", self.q_limit_)):
            st = alarm_state(s[stat].to_numpy(), lim, high=True, on_delay=on_delay, off_delay=off_delay)
            for a, b in _runs(st):
                rows.append({"alarm": f"{name}.{stat}", "tag": name, "condition": stat, "start": X.index[a],
                             "end": X.index[b] if b < len(X) else pd.NaT, "priority": 2})
        return AlarmLog(pd.DataFrame(rows, columns=["alarm", "tag", "condition", "start", "end", "priority"]))


class ModeBasedLimits(BaseEstimator):
    """State-based (mode-dependent) alarm limits.

    Limits are placed at quantiles of normal data separately for every
    operating mode, so that a change of throughput does not raise alarms that
    are normal for the new mode (dynamic / state-based alarming, Wang & Chen
    2016; ISA-18.2 "designed suppression").

    Parameters
    ----------
    quantile : float
    margin : float
        Extra margin as a fraction of the per-mode range.
    """

    def __init__(self, quantile: float = 0.999, margin: float = 0.3, deadband_fraction: float = 0.05):
        self.quantile = quantile
        self.margin = margin
        self.deadband_fraction = deadband_fraction

    def fit(self, X: pd.DataFrame, modes):
        modes = np.asarray(modes)
        self.limits_ = {}
        for m in np.unique(modes):
            Xm = X[modes == m]
            rows = {}
            for c in X.columns:
                x = Xm[c].to_numpy(float)
                lo, hi = np.quantile(x, [1 - self.quantile, self.quantile])
                r = hi - lo
                rows[c] = {"HI": hi + self.margin * r, "LO": lo - self.margin * r, "deadband": self.deadband_fraction * r}
            self.limits_[m] = rows
        return self

    def to_mad(self, mode) -> MasterAlarmDatabase:
        lim = self.limits_[mode]
        return MasterAlarmDatabase.from_limits({c: {"HI": v["HI"], "LO": v["LO"]} for c, v in lim.items()},
                                               deadband={c: v["deadband"] for c, v in lim.items()})

    def apply(self, X: pd.DataFrame, modes) -> AlarmLog:
        """Alarms raised with the limits of the current mode."""
        modes = np.asarray(modes)
        logs = []
        change = np.flatnonzero(np.r_[True, modes[1:] != modes[:-1], True])
        for s, e in zip(change[:-1], change[1:]):
            m = modes[s]
            if m not in self.limits_:
                continue
            logs.append(self.to_mad(m).apply(X.iloc[s:e]))
        return logs[0].concat(*logs[1:]) if logs else AlarmLog(pd.DataFrame({"alarm": [], "start": []}))
