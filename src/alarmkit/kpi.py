"""Alarm-system performance metrics in seven categories.

Dörgő et al. (CHERD 2021; thesis ch. 2) group the data-based metrics of alarm
systems by the question they answer:

* **load** — is the operator overloaded? (alarm rates, peaks, floods, priority
  distribution);
* **diagnostic** — which alarms cause the problems? (bad actors, chattering,
  fleeting and stale alarms);
* **deployment** — how far is a rationalisation project? (share of alarms
  rationalised, documented, prioritised);
* **scaling** — rates normalised per operator position, per time unit, per tag;
* **audit** — unauthorised changes and suppressions (deviations from the
  master alarm database);
* **design** — how good are the limits? (false and missed alarm rate,
  detection delay; needs ground truth);
* **operator** — quality from the operator's side (actionability,
  acknowledgement times, shelving, parameter changes).

The first two dominate industrial practice; the thesis argues that quality
(informativeness, actionability) must be measured as well, because a pure
load target rewards the deletion of useful alarms.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .log import AlarmLog, to_timedelta

__all__ = [
    "annunciated", "alarm_rate", "load_metrics", "top_bad_actors", "priority_distribution", "run_lengths",
    "chatter_index", "chattering_alarms", "fleeting_alarms", "stale_alarms", "standing_alarms",
    "duration_statistics", "eemua_level", "EEMUA_LEVELS", "ISA_TARGETS", "isa_benchmark", "KPIReport",
    "daily_kpis", "alarms_per_window",
]


def annunciated(log: AlarmLog) -> AlarmLog:
    """Alarms that reached the operator: alarms and warnings that were not shelved or suppressed."""
    out = log.alarms_only()
    df = out.to_frame()
    m = np.ones(len(df), dtype=bool)
    for col in ("shelved", "suppressed"):
        if col in df:
            m &= ~df[col].fillna(False).astype(bool).to_numpy()
    return out[m]


def alarm_rate(log: AlarmLog, freq="10min", by: str | None = None) -> pd.Series | pd.DataFrame:
    """Annunciated alarms per time bin (per column value with ``by``, e.g. ``"console"``)."""
    last = log.to_frame()["start"].max() if len(log) else log.end_time
    return annunciated(log).counts(freq, by=by, start=log.start_time.floor(to_timedelta(freq)), end=last)


def alarms_per_window(log: AlarmLog, window="10min") -> pd.Series:
    """Number of annunciated alarms in the trailing ``window`` at each activation."""
    a = annunciated(log).to_frame()
    s = pd.Series(1, index=pd.DatetimeIndex(a["start"]))
    return s.rolling(to_timedelta(window)).sum()


def load_metrics(log: AlarmLog, *, by: str | None = None, flood_threshold: int = 10,
                 flood_window="10min") -> pd.Series:
    """Load-based metrics of ISA-18.2 / EEMUA 191.

    Rates are per operating position: with ``by="console"`` the metric is
    computed per console and the worst console is reported (``by=None`` treats
    the whole log as one position).

    Returns
    -------
    pandas.Series
        ``avg_per_10min``, ``avg_per_hour``, ``avg_per_day``,
        ``peak_per_10min``, ``pct_10min_over_10``, ``pct_hours_over_30``,
        ``pct_time_in_flood``, ``n_floods``, ``top10_share``, ``n_annunciated``.
    """
    if by is not None and by in log.columns:
        groups = [log.filter(**{by: v}) for v in sorted(log.to_frame()[by].dropna().unique())]
        res = pd.DataFrame([load_metrics(g, flood_threshold=flood_threshold, flood_window=flood_window)
                            for g in groups])
        worst = res.max()
        worst["top10_share"] = load_metrics(log)["top10_share"]
        return worst
    from .floods import detect_floods

    a = annunciated(log)
    days = max(log.span.total_seconds() / 86400.0, 1e-9)
    r10 = alarm_rate(log, "10min")
    rh = alarm_rate(log, "1h")
    floods = detect_floods(log, threshold=flood_threshold, window=flood_window)
    flood_time = float((floods["end"] - floods["start"]).dt.total_seconds().sum()) if len(floods) else 0.0
    top = top_bad_actors(log, 10)
    return pd.Series({
        "n_annunciated": len(a),
        "avg_per_10min": len(a) / (days * 144),
        "avg_per_hour": len(a) / (days * 24),
        "avg_per_day": len(a) / days,
        "peak_per_10min": float(r10.max()) if len(r10) else 0.0,
        "pct_10min_over_10": 100.0 * float((r10 > 10).mean()) if len(r10) else 0.0,
        "pct_hours_over_30": 100.0 * float((rh > 30).mean()) if len(rh) else 0.0,
        "pct_time_in_flood": 100.0 * flood_time / (days * 86400),
        "n_floods": len(floods),
        "top10_share": 100.0 * float(top["share"].sum()) if len(top) else 0.0,
    })


def top_bad_actors(log: AlarmLog, n: int = 10) -> pd.DataFrame:
    """The most frequent annunciated alarms with their share of the total load.

    Returns a frame with ``alarm``, ``count``, ``share`` (fraction of all
    annunciations) and ``cumulative`` (the Pareto line).
    """
    a = annunciated(log).to_frame()
    vc = a["alarm"].value_counts()
    tot = vc.sum()
    out = pd.DataFrame({"alarm": vc.index, "count": vc.to_numpy()})
    out["share"] = out["count"] / tot if tot else 0.0
    out["cumulative"] = out["share"].cumsum()
    return out.head(n).reset_index(drop=True)


def priority_distribution(log: AlarmLog) -> pd.Series:
    """Share of annunciated alarms by priority (target ≈ 80/15/5 % low/medium/high)."""
    a = annunciated(log).to_frame()
    return a["priority"].astype(str).value_counts(normalize=True).sort_index()


def run_lengths(log: AlarmLog) -> dict[str, np.ndarray]:
    """Run lengths (s) per alarm: times between consecutive activations of the same state."""
    df = log.alarms_only().to_frame()
    out = {}
    for a, g in df.groupby("alarm"):
        t = g["start"].sort_values().to_numpy()
        out[a] = (np.diff(t) / np.timedelta64(1, "s")).astype(float)
    return out


def chatter_index(log: AlarmLog, tau: float | None = None, min_count: int = 2) -> pd.Series:
    """Chatter index ψ of each alarm (Kondaveeti et al., 2013; thesis app. 9.3).

    .. math:: \\psi_\\tau = \\sum_{r=1}^{\\tau} P_{r,\\tau}\\,\\frac{1}{r},\\qquad
              P_{r,\\tau}=\\frac{n_r}{\\sum_{r'\\le\\tau} n_{r'}}

    where :math:`n_r` is the number of run lengths of :math:`r` seconds. With
    ``tau=None`` all run lengths are used (the original index); with a finite
    ``tau`` run lengths longer than ``tau`` are ignored (the modified index of
    the thesis, ``tau=1200`` s for the delayed-coker study). Run lengths are
    rounded up to whole seconds. ISA-18.2 regards an alarm with three or more
    activations a minute as chattering, which gives the cut-off
    :math:`\\psi = 3/60 = 0.05` alarm/s.

    >>> import pandas as pd
    >>> log = AlarmLog(pd.DataFrame({"alarm": ["a"] * 4 + ["b"] * 2, "start": [0, 2, 4, 6, 0, 600]}))
    >>> chatter_index(log).round(3).to_dict()
    {'a': 0.5, 'b': 0.002}
    """
    out = {}
    for a, r in run_lengths(log).items():
        if len(r) + 1 < min_count or len(r) == 0:
            continue
        r = np.maximum(np.ceil(r), 1.0)
        if tau is not None:
            r = r[r <= tau]
        out[a] = float(np.mean(1.0 / r)) if len(r) else 0.0
    return pd.Series(out, name="chatter_index").sort_values(ascending=False)


def chattering_alarms(log: AlarmLog, cutoff: float = 0.05, tau: float | None = None,
                      min_count: int = 10) -> pd.DataFrame:
    """Alarms whose chatter index exceeds ``cutoff`` (default 3 alarms/min).

    Also reports the ISA-18.2 count: the number of one-minute windows with
    three or more activations of the alarm.
    """
    ci = chatter_index(log, tau=tau, min_count=min_count)
    df = log.alarms_only().to_frame()
    rows = []
    for a, v in ci.items():
        t = df.loc[df["alarm"] == a, "start"]
        cnt = pd.Series(1, index=pd.DatetimeIndex(t)).rolling("60s").sum()
        rows.append({"alarm": a, "chatter_index": v, "count": len(t),
                     "isa_chatter_events": int((cnt >= 3).sum()), "chattering": v >= cutoff})
    out = pd.DataFrame(rows, columns=["alarm", "chatter_index", "count", "isa_chatter_events", "chattering"])
    return out.sort_values("chatter_index", ascending=False).reset_index(drop=True)


def fleeting_alarms(log: AlarmLog, max_duration: float = 10.0, min_count: int = 5) -> pd.DataFrame:
    """Share of annunciations shorter than ``max_duration`` seconds, per alarm."""
    df = log.alarms_only().to_frame()
    df["d"] = (df["end"] - df["start"]).dt.total_seconds()
    g = df.dropna(subset=["d"]).groupby("alarm")["d"]
    out = pd.DataFrame({"count": g.size(), "fleeting": g.apply(lambda d: int((d < max_duration).sum()))})
    out["fleeting_share"] = out["fleeting"] / out["count"]
    out = out[out["count"] >= min_count]
    return out.sort_values("fleeting_share", ascending=False).reset_index().rename(columns={"index": "alarm"})


def stale_alarms(log: AlarmLog, threshold="24h", now=None) -> pd.DataFrame:
    """Annunciations that stayed active longer than ``threshold`` (default 24 h).

    Alarms without an end time count until ``now`` (default: end of the log).
    """
    thr = to_timedelta(threshold)
    df = log.alarms_only().to_frame()
    end = df["end"].fillna(pd.Timestamp(now) if now is not None else log.end_time)
    df["duration"] = end - df["start"]
    st = df[df["duration"] > thr]
    return st[["alarm", "start", "end", "duration"]].sort_values("duration", ascending=False).reset_index(drop=True)


def standing_alarms(log: AlarmLog, freq="1h", default_duration=None) -> pd.Series:
    """Number of alarms standing (active) in each bin — the operator's background load."""
    return log.alarms_only().active_count(freq, default_duration=default_duration).rename("standing")


def duration_statistics(log: AlarmLog) -> pd.Series:
    """Distribution summary of annunciation durations (s): quantiles and share below 10/60/200 s."""
    d = log.alarms_only().durations().dropna()
    if len(d) == 0:
        return pd.Series(dtype=float)
    return pd.Series({"median": d.median(), "q10": d.quantile(0.1), "q90": d.quantile(0.9),
                      "share_lt_10s": float((d < 10).mean()), "share_lt_60s": float((d < 60).mean()),
                      "share_lt_200s": float((d < 200).mean()), "share_gt_1h": float((d > 3600).mean())})


# EEMUA 191 performance levels on the chart of average vs. peak alarm rate per
# 10 minutes. The boundaries are an approximation of the published chart;
# override them with ``levels=`` where a site uses its own.
EEMUA_LEVELS = pd.DataFrame(
    [("predictive", 1.0, 10.0), ("robust", 1.0, 100.0), ("stable", 1.0, np.inf), ("reactive", 10.0, np.inf),
     ("overloaded", np.inf, np.inf)],
    columns=["level", "max_avg", "max_peak"],
)


def eemua_level(avg_per_10min: float, peak_per_10min: float, levels: pd.DataFrame | None = None) -> str:
    """Performance level of an alarm system on the EEMUA 191 chart.

    >>> eemua_level(0.5, 8), eemua_level(0.5, 60), eemua_level(4, 200), eemua_level(20, 300)
    ('predictive', 'robust', 'reactive', 'overloaded')
    """
    L = EEMUA_LEVELS if levels is None else levels
    for _, r in L.iterrows():
        if avg_per_10min < r["max_avg"] and peak_per_10min < r["max_peak"]:
            return r["level"]
    return str(L["level"].iloc[-1])


# ISA-18.2-2016 (Table 2.2 of the thesis) and the action limits of Table 4.1
ISA_TARGETS = pd.DataFrame([
    ("avg_per_day", "Annunciated alarms per day per position", 150, 300),
    ("avg_per_hour", "Annunciated alarms per hour per position", 6, 12),
    ("avg_per_10min", "Annunciated alarms per 10 min per position", 1, 2),
    ("pct_hours_over_30", "Hours with more than 30 alarms (%)", 1, 5),
    ("pct_10min_over_10", "10-minute periods with more than 10 alarms (%)", 1, 5),
    ("peak_per_10min", "Maximum alarms in a 10-minute period", 10, 10),
    ("pct_time_in_flood", "Time in flood condition (%)", 1, 5),
    ("top10_share", "Share of the 10 most frequent alarms (%)", 5, 20),
    ("n_chattering", "Chattering alarms", 0, 0),
    ("pct_stale", "Stale alarms (>24 h, % of alarms)", 5, 5),
], columns=["metric", "description", "target", "action_limit"])


def isa_benchmark(log: AlarmLog, *, by: str | None = None) -> pd.DataFrame:
    """Compare the log with the ISA-18.2 performance targets.

    Returns one row per metric with ``value``, ``target``, ``action_limit``
    and ``status`` (``"ok"``, ``"above target"`` or ``"action"``).
    """
    lm = load_metrics(log, by=by)
    ch = chattering_alarms(log)
    st = stale_alarms(log)
    n_alarms = max(len(annunciated(log)), 1)
    vals = dict(lm)
    vals["n_chattering"] = int(ch["chattering"].sum()) if len(ch) else 0
    vals["pct_stale"] = 100.0 * len(st) / n_alarms
    out = ISA_TARGETS.copy()
    out["value"] = out["metric"].map(vals)
    out["status"] = np.where(out["value"] <= out["target"], "ok",
                             np.where(out["value"] <= out["action_limit"], "above target", "action"))
    return out[["metric", "description", "value", "target", "action_limit", "status"]]


def daily_kpis(log: AlarmLog, freq="1D") -> pd.DataFrame:
    """Load and diagnostic KPIs per day (or other period): the input of drift monitoring."""
    rows = []
    for t0 in pd.date_range(log.start_time.floor(to_timedelta(freq)), log.end_time, freq=to_timedelta(freq)):
        sub = log.filter(start=t0, end=t0 + to_timedelta(freq))
        if len(sub.alarms_only()) == 0:
            rows.append({"period": t0, "n_annunciated": 0, "peak_per_10min": 0, "top1_share": 0.0,
                         "n_unique": 0})
            continue
        a = annunciated(sub).to_frame()
        r10 = sub.alarms_only().counts("10min")
        vc = a["alarm"].value_counts(normalize=True)
        rows.append({"period": t0, "n_annunciated": len(a), "peak_per_10min": int(r10.max()) if len(r10) else 0,
                     "top1_share": float(vc.iloc[0]) if len(vc) else 0.0, "n_unique": int(a["alarm"].nunique())})
    return pd.DataFrame(rows).set_index("period")


@dataclass
class KPIReport:
    """All seven categories of alarm-system metrics for one log.

    Parameters
    ----------
    log : AlarmLog
    mad : MasterAlarmDatabase, optional
        Needed for the deployment and audit metrics.
    running : MasterAlarmDatabase, optional
        The configuration found in the control system (audit).
    by : str, optional
        Column of the operator position (e.g. ``"console"``).
    action_window : time-like
        Window of the actionability metric (thesis: one minute).
    truth : str, optional
        Column with the ground-truth state (``0``/``"normal"`` = normal) for
        the design metrics.

    Examples
    --------
    >>> from alarmkit.datasets import load_plant
    >>> rep = KPIReport(load_plant(days=2).log, by="console")
    >>> sorted(rep.to_frame()["category"].unique())[:3]
    ['audit', 'deployment', 'design']
    """

    log: AlarmLog
    mad: object = None
    running: object = None
    by: str | None = None
    action_window: object = "60s"
    truth: str | None = "fault_id"
    results: dict = field(default_factory=dict, init=False)

    def __post_init__(self):
        self.results = {
            "load": self.load(), "diagnostic": self.diagnostic(), "deployment": self.deployment(),
            "scaling": self.scaling(), "audit": self.audit(), "design": self.design(), "operator": self.operator(),
        }

    def load(self) -> pd.Series:
        s = load_metrics(self.log, by=self.by)
        avg, peak = s["avg_per_10min"], s["peak_per_10min"]
        s["eemua_level"] = eemua_level(avg, peak)
        pr = priority_distribution(self.log)
        for k, v in pr.items():
            s[f"priority_{k or 'none'}_share"] = float(v)
        return s

    def diagnostic(self) -> pd.Series:
        ch = chattering_alarms(self.log)
        fl = fleeting_alarms(self.log)
        st = stale_alarms(self.log)
        top = top_bad_actors(self.log, 1)
        return pd.Series({
            "top1_alarm": top["alarm"].iloc[0] if len(top) else "",
            "top1_share": float(top["share"].iloc[0]) if len(top) else 0.0,
            "n_chattering": int(ch["chattering"].sum()) if len(ch) else 0,
            "max_chatter_index": float(ch["chatter_index"].max()) if len(ch) else 0.0,
            "n_fleeting_alarms": int((fl["fleeting_share"] > 0.5).sum()) if len(fl) else 0,
            "n_stale": len(st),
            "n_states": len(self.log.alarms_only().alarms),
        })

    def deployment(self) -> pd.Series:
        if self.mad is None:
            return pd.Series({"pct_rationalized": np.nan, "pct_with_action": np.nan, "pct_prioritized": np.nan})
        df = self.mad.to_frame()
        occ = set(self.log.alarms_only().alarms)
        return pd.Series({
            "pct_rationalized": 100.0 * float((df["consequence"].astype(str) != "").mean()),
            "pct_with_action": 100.0 * float((df["corrective_action"].astype(str) != "").mean()),
            "pct_prioritized": 100.0 * float((df["priority"].astype(str) != "").mean()),
            "pct_configured_never_raised": 100.0 * float((~df["alarm"].isin(occ)).mean()),
            "n_raised_not_configured": len(occ - set(df["alarm"])),
        })

    def scaling(self) -> pd.Series:
        a = annunciated(self.log).to_frame()
        days = max(self.log.span.total_seconds() / 86400.0, 1e-9)
        out = {"alarms_per_tag_per_day": len(a) / max(a["tag"].nunique(), 1) / days,
               "n_tags": int(a["tag"].nunique())}
        if self.by and self.by in a:
            for k, g in a.groupby(self.by):
                out[f"per_day_{k}"] = len(g) / days
        return pd.Series(out)

    def audit(self) -> pd.Series:
        out = {"n_deviations": np.nan, "n_shelved": np.nan, "n_suppressed": np.nan}
        if self.mad is not None and self.running is not None:
            out["n_deviations"] = len(self.mad.audit(self.running))
        df = self.log.to_frame()
        if "shelved" in df:
            out["n_shelved"] = int(df["shelved"].fillna(False).astype(bool).sum())
        out["n_shelve_actions"] = int((df["condition"] == "SHELVE").sum())
        if "suppressed" in df:
            out["n_suppressed"] = int(df["suppressed"].fillna(False).astype(bool).sum())
        return pd.Series(out)

    def design(self) -> pd.Series:
        df = annunciated(self.log).to_frame()
        if self.truth is None or self.truth not in df:
            return pd.Series({"pct_alarms_in_normal_operation": np.nan})
        normal = df[self.truth].isin([0, "0", "normal", "Normal", "Normal operation"])
        return pd.Series({"pct_alarms_in_normal_operation": 100.0 * float(normal.mean())})

    def operator(self) -> pd.Series:
        from .operator import actionability

        df = self.log.to_frame()
        out = {"actionability": actionability(self.log, self.action_window)["overall"]}
        a = annunciated(self.log).to_frame()
        if "ack" in a:
            ack = (a["ack"] - a["start"]).dt.total_seconds()
            out["pct_acknowledged"] = 100.0 * float(ack.notna().mean())
            out["median_ack_time_s"] = float(ack.median()) if ack.notna().any() else np.nan
            ret = (a["end"] - a["start"]).dt.total_seconds()
            out["pct_rtn_before_ack"] = 100.0 * float(((ret < ack) | ack.isna()).mean())
        out["n_operator_actions"] = int((df["kind"] == "action").sum())
        return pd.Series(out)

    def to_frame(self) -> pd.DataFrame:
        """Long table: ``category``, ``metric``, ``value``."""
        rows = []
        for cat, s in self.results.items():
            for k, v in s.items():
                rows.append({"category": cat, "metric": k, "value": v})
        return pd.DataFrame(rows)

    def compare(self, other: KPIReport, labels=("before", "after")) -> pd.DataFrame:
        """Side-by-side comparison with another report (before/after rationalisation)."""
        a = self.to_frame().set_index(["category", "metric"])["value"].rename(labels[0])
        b = other.to_frame().set_index(["category", "metric"])["value"].rename(labels[1])
        out = pd.concat([a, b], axis=1)

        def _chg(r):
            try:
                x, y = float(r[labels[0]]), float(r[labels[1]])
                return 100.0 * (y - x) / abs(x) if x else np.nan
            except (TypeError, ValueError):
                return np.nan

        out["change_pct"] = out.apply(_chg, axis=1)
        return out.reset_index()
