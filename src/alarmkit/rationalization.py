"""Alarm rationalisation support: the worksheet of candidates, what-if studies and before/after comparison.

Rationalisation (ISA-18.2) reviews every alarm against the alarm philosophy:
is it needed, is it unique, is the limit right, what is the operator expected
to do, how fast, and how important is it. The data cannot decide these
questions, but it can show which alarms to review first and what each
change would have done to the recorded history.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .kpi import KPIReport, annunciated, chatter_index, fleeting_alarms
from .log import AlarmLog
from .operator import actionability
from .preprocessing import DelayTimerFilter

__all__ = ["rationalization_worksheet", "delay_what_if", "compare_logs"]


def rationalization_worksheet(log: AlarmLog, mad=None, *, similarity_threshold: float = 0.8,
                              chatter_cutoff: float = 0.05, stale_hours: float = 24.0, action_window="60s",
                              tau: float | None = 1200.0) -> pd.DataFrame:
    """One row per alarm with the evidence and suggested review actions.

    Columns: ``count``, ``share`` of the load, ``chatter_index``,
    ``fleeting_share`` (<10 s), ``median_duration_s``, ``max_duration_h``,
    ``actioned_share``, ``redundant_with`` (most similar alarm when the
    similarity exceeds ``similarity_threshold``), ``in_mad``, ``priority``,
    ``suggestions`` and ``review_score`` (the order of review).
    """
    from .correlation import alarm_similarity

    a = annunciated(log)
    df = a.to_frame()
    if len(df) == 0:
        return pd.DataFrame()
    cnt = df["alarm"].value_counts()
    ci = chatter_index(log, tau=tau, min_count=5)
    fl = fleeting_alarms(log, min_count=1).set_index("alarm")["fleeting_share"] if log.has_ends() else pd.Series(dtype=float)
    d = log.alarms_only().to_frame()
    d["dur"] = (d["end"] - d["start"]).dt.total_seconds()
    med = d.groupby("alarm")["dur"].median()
    mx = d.groupby("alarm")["dur"].max() / 3600.0
    act = actionability(log, action_window)["per_alarm"].set_index("alarm")["share"]
    red = {}
    try:
        S = alarm_similarity(log, freq="1min", mode="active", method="jaccard", dilate=1, min_count=3,
                             default_duration="1min")
        for x in S.index:
            s = S.loc[x].drop(x)
            if len(s) and s.max() >= similarity_threshold:
                red[x] = f"{s.idxmax()} ({s.max():.2f})"
    except Exception:  # pragma: no cover - similarity is optional evidence
        pass
    madf = mad.to_frame().set_index("alarm") if mad is not None else None
    overall_act = actionability(log, action_window)["overall"]
    # judge single alarms only when the operators' actions are logged regularly
    has_actions = (log.to_frame()["kind"] == "action").any() and overall_act >= 0.05
    rows = []
    for al, c in cnt.items():
        sug = []
        c_i = float(ci.get(al, 0.0))
        f_s = float(fl.get(al, np.nan)) if len(fl) else np.nan
        m_h = float(mx.get(al, np.nan))
        acts = float(act.get(al, np.nan)) if has_actions else np.nan
        if c_i >= chatter_cutoff:
            sug.append("chattering: add deadband or off-delay")
        if not np.isnan(f_s) and f_s > 0.5:
            sug.append("fleeting: add on-delay")
        if not np.isnan(m_h) and m_h > stale_hours:
            sug.append("stale: review limit or use state-based alarming")
        if al in red:
            sug.append(f"redundant with {red[al]}: group or remove")
        if has_actions and not np.isnan(acts) and acts < 0.05 and c >= 10:
            sug.append("rarely actioned: confirm a response exists or remove")
        if madf is not None and al not in madf.index:
            sug.append("not in the master alarm database: rationalise")
        share = c / cnt.sum()
        score = share * 10 + min(c_i / chatter_cutoff, 3) + (1 if al in red else 0) + \
            (1 if (not np.isnan(m_h) and m_h > stale_hours) else 0)
        rows.append({"alarm": al, "count": int(c), "share": share, "chatter_index": c_i, "fleeting_share": f_s,
                     "median_duration_s": float(med.get(al, np.nan)), "max_duration_h": m_h,
                     "actioned_share": acts, "redundant_with": red.get(al, ""),
                     "in_mad": (al in madf.index) if madf is not None else np.nan,
                     "priority": (madf.at[al, "priority"] if madf is not None and al in madf.index else ""),
                     "suggestions": "; ".join(sug), "review_score": score})
    out = pd.DataFrame(rows).sort_values("review_score", ascending=False).reset_index(drop=True)
    if madf is not None:
        never = sorted(set(madf.index) - set(cnt.index))
        if never:
            extra = pd.DataFrame({"alarm": never, "count": 0, "suggestions": "never raised: confirm it is needed"})
            out = pd.concat([out, extra], ignore_index=True)
    return out


def delay_what_if(log: AlarmLog, alarms=None, on_delays=(0, 5, 10, 30, 60), off_delays=(0, 30, 60, 120)) -> pd.DataFrame:
    """Annunciations that on/off delay-timers would have removed from the recorded log.

    Returns one row per alarm and delay combination: ``remaining``,
    ``reduction`` (share removed) and ``mean_added_delay_s`` (the on-delay,
    paid by every annunciation that remains).
    """
    target = log.alarms_only() if alarms is None else log.filter(alarms=alarms)
    base = target.to_frame()["alarm"].value_counts()
    rows = []
    for on in on_delays:
        for off in off_delays:
            res = DelayTimerFilter(on_delay=on, off_delay=off).transform(target).to_frame()["alarm"].value_counts()
            for al, n0 in base.items():
                n1 = int(res.get(al, 0))
                rows.append({"alarm": al, "on_delay": on, "off_delay": off, "original": int(n0), "remaining": n1,
                             "reduction": 1 - n1 / n0, "mean_added_delay_s": on})
    return pd.DataFrame(rows)


def compare_logs(before: AlarmLog, after: AlarmLog, labels=("before", "after"), **kw) -> pd.DataFrame:
    """KPIs of two periods side by side (e.g. before and after rationalisation, thesis ch. 2.4)."""
    return KPIReport(before, **kw).compare(KPIReport(after, **kw), labels=labels)
