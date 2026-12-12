"""Alarm and event logs, episodes and episode sets.

The :class:`AlarmLog` is the data structure every other module works on: one
row per annunciation (an alarm, a warning, an operator action or a system
event) with the alarm state, its activation and return-to-normal times and
optional attributes. :class:`EpisodeSet` holds traces or alarm floods as
sequences of states, the input of the sequence miners, flood analysis,
predictors and classifiers.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

__all__ = ["AlarmLog", "Episode", "EpisodeSet", "to_timedelta", "CANONICAL_COLUMNS"]

CANONICAL_COLUMNS = ["alarm", "tag", "condition", "start", "end", "priority", "kind"]
_KINDS = ("alarm", "warning", "action", "event")


def to_timedelta(value) -> pd.Timedelta:
    """Convert a window specification to a :class:`pandas.Timedelta`.

    Integers and floats are seconds; strings use the pandas syntax
    (``"10min"``, ``"60s"``, ``"2h"``).

    >>> to_timedelta(90), to_timedelta("10min")
    (Timedelta('0 days 00:01:30'), Timedelta('0 days 00:10:00'))
    """
    if value is None:
        return None
    if isinstance(value, pd.Timedelta):
        return value
    if isinstance(value, (int, float, np.integer, np.floating)):
        return pd.Timedelta(seconds=float(value))
    return pd.Timedelta(value)


def _to_datetime(values) -> pd.Series:
    s = pd.Series(values)
    if pd.api.types.is_datetime64_any_dtype(s):
        return pd.to_datetime(s)
    if pd.api.types.is_numeric_dtype(s):
        return pd.to_datetime(s.astype(float), unit="s")
    return pd.to_datetime(s)


class AlarmLog:
    """An alarm and event (A&E) log.

    Parameters
    ----------
    data : pandas.DataFrame or AlarmLog
        One row per annunciation.
    alarm, tag, condition, start, end, priority, kind : str, optional
        Names of the columns of ``data`` that hold the canonical fields, when
        they differ from the canonical names. ``alarm`` (the state id) is built
        as ``tag + "." + condition`` when missing; ``tag`` is the part of the
        alarm id before the last dot when missing. ``start`` is required;
        numbers are read as seconds.
    sort : bool
        Sort the events by activation time.

    Notes
    -----
    Canonical columns: ``alarm``, ``tag``, ``condition``, ``start``, ``end``,
    ``priority``, ``kind`` (``"alarm"``, ``"warning"``, ``"action"``,
    ``"event"``). Any other column (``ack``, ``unit``, ``console``, ``trace``,
    ``fault``, ...) is kept. Objects are immutable: every method returns a new
    log.

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame({"tag": ["TI1", "PI2", "TI1"], "condition": ["HI", "LO", "HI"],
    ...                    "start": [0, 30, 400], "end": [20, 90, 410]})
    >>> log = AlarmLog(df)
    >>> len(log), log.alarms
    (3, ['PI2.LO', 'TI1.HI'])
    >>> log.durations().tolist()
    [20.0, 60.0, 10.0]
    """

    def __init__(self, data, *, alarm=None, tag=None, condition=None, start=None, end=None,
                 priority=None, kind=None, sort: bool = True):
        if isinstance(data, AlarmLog):
            df = data._df.copy()
        else:
            df = pd.DataFrame(data).copy()
            rename = {v: k for k, v in dict(alarm=alarm, tag=tag, condition=condition, start=start,
                                             end=end, priority=priority, kind=kind).items() if v is not None}
            df = df.rename(columns=rename)
            if "start" not in df:
                for cand in ("timestamp", "time", "t", "activation"):
                    if cand in df:
                        df = df.rename(columns={cand: "start"})
                        break
            if "start" not in df:
                raise ValueError("an alarm log needs a 'start' (activation time) column")
            df["start"] = _to_datetime(df["start"]).values
            if "end" in df:
                df["end"] = _to_datetime(df["end"]).values
            else:
                df["end"] = pd.NaT
            if "condition" not in df:
                df["condition"] = ""
            df["condition"] = df["condition"].fillna("").astype(str)
            if "alarm" not in df:
                if "tag" not in df:
                    raise ValueError("an alarm log needs an 'alarm' or a 'tag' column")
                tagstr = df["tag"].astype(str)
                df["alarm"] = np.where(df["condition"] != "", tagstr + "." + df["condition"], tagstr)
            df["alarm"] = df["alarm"].astype(str)
            if "tag" not in df:
                df["tag"] = df["alarm"].str.rsplit(".", n=1).str[0]
            df["tag"] = df["tag"].astype(str)
            if "priority" not in df:
                df["priority"] = ""
            if "kind" not in df:
                df["kind"] = "alarm"
            df["kind"] = df["kind"].fillna("alarm").astype(str).str.lower()
            df["kind"] = df["kind"].replace({"operatoraction": "action", "operator_action": "action",
                                             "operator action": "action"})
            extra = [c for c in df.columns if c not in CANONICAL_COLUMNS]
            df = df[CANONICAL_COLUMNS + extra]
        if sort:
            df = df.sort_values("start", kind="stable")
        self._df = df.reset_index(drop=True)

    # ------------------------------------------------------------------ basics
    @property
    def df(self) -> pd.DataFrame:
        """A copy of the event table."""
        return self._df.copy()

    def to_frame(self) -> pd.DataFrame:
        """The event table as a DataFrame (copy)."""
        return self._df.copy()

    def __len__(self) -> int:
        return len(self._df)

    def __repr__(self) -> str:
        if len(self) == 0:
            return "AlarmLog(empty)"
        kinds = self._df["kind"].value_counts().to_dict()
        k = ", ".join(f"{v} {n}" for n, v in kinds.items())
        return (f"AlarmLog({len(self)} events: {k}; {len(self.alarms)} states on {len(self.tags)} tags; "
                f"{self.start_time:%Y-%m-%d %H:%M} – {self.end_time:%Y-%m-%d %H:%M})")

    def __getitem__(self, key):
        if isinstance(key, str):
            return self._df[key].copy()
        if isinstance(key, slice):
            return self._new(self._df.iloc[key])
        if isinstance(key, (np.ndarray, list, pd.Series)):
            arr = np.asarray(key)
            return self._new(self._df[arr] if arr.dtype == bool else self._df.iloc[arr])
        raise TypeError("index with a column name, a slice, an index array or a boolean mask")

    def _new(self, df: pd.DataFrame) -> AlarmLog:
        out = AlarmLog.__new__(AlarmLog)
        out._df = df.reset_index(drop=True)
        return out

    @property
    def columns(self) -> list[str]:
        return list(self._df.columns)

    @property
    def alarms(self) -> list[str]:
        """Sorted list of the distinct states (alarm ids)."""
        return sorted(self._df["alarm"].unique().tolist())

    @property
    def tags(self) -> list[str]:
        """Sorted list of the distinct tags."""
        return sorted(self._df["tag"].unique().tolist())

    @property
    def start_time(self) -> pd.Timestamp:
        return self._df["start"].min()

    @property
    def end_time(self) -> pd.Timestamp:
        ends = self._df["end"].max()
        starts = self._df["start"].max()
        return starts if pd.isna(ends) else max(ends, starts)

    @property
    def span(self) -> pd.Timedelta:
        """Time covered by the log."""
        return self.end_time - self.start_time

    def durations(self) -> pd.Series:
        """Duration of each annunciation in seconds (NaN if the end is unknown)."""
        return (self._df["end"] - self._df["start"]).dt.total_seconds()

    def has_ends(self) -> bool:
        return bool(self._df["end"].notna().any())

    # --------------------------------------------------------------- filtering
    def filter(self, *, kind=None, alarms=None, tags=None, start=None, end=None, mask=None,
               exclude_alarms=None, **equals) -> AlarmLog:
        """Select events.

        Parameters
        ----------
        kind : str or list of str, optional
            Keep these kinds (``"alarm"``, ``"warning"``, ``"action"``, ``"event"``).
        alarms, tags : list, optional
            Keep these states or tags.
        exclude_alarms : list, optional
            Drop these states.
        start, end : time-like, optional
            Keep events activated in ``[start, end)``.
        mask : array of bool, optional
            Row mask.
        **equals
            ``column=value`` (or a list of values) conditions.
        """
        df = self._df
        m = np.ones(len(df), dtype=bool)
        if kind is not None:
            kinds = [kind] if isinstance(kind, str) else list(kind)
            m &= df["kind"].isin(kinds).to_numpy()
        if alarms is not None:
            m &= df["alarm"].isin(list(alarms)).to_numpy()
        if exclude_alarms is not None:
            m &= ~df["alarm"].isin(list(exclude_alarms)).to_numpy()
        if tags is not None:
            m &= df["tag"].isin(list(tags)).to_numpy()
        if start is not None:
            m &= (df["start"] >= pd.Timestamp(start)).to_numpy()
        if end is not None:
            m &= (df["start"] < pd.Timestamp(end)).to_numpy()
        if mask is not None:
            m &= np.asarray(mask, dtype=bool)
        for col, val in equals.items():
            vals = val if isinstance(val, (list, tuple, set, np.ndarray)) else [val]
            m &= df[col].isin(list(vals)).to_numpy()
        return self._new(df[m])

    def alarms_only(self) -> AlarmLog:
        """Alarms and warnings (no operator actions and system events)."""
        return self.filter(kind=["alarm", "warning"])

    def actions(self) -> AlarmLog:
        """Operator actions."""
        return self.filter(kind="action")

    def assign(self, **columns) -> AlarmLog:
        """Return a log with new or replaced columns (values or callables of the frame)."""
        return self._new(self._df.assign(**columns))

    def drop(self, rows) -> AlarmLog:
        """Drop rows given by a boolean mask or integer positions."""
        rows = np.asarray(rows)
        keep = ~rows if rows.dtype == bool else ~np.isin(np.arange(len(self)), rows)
        return self._new(self._df[keep])

    def concat(self, *others: AlarmLog) -> AlarmLog:
        """Concatenate logs and sort by activation time."""
        frames = [self._df] + [o._df for o in others]
        return AlarmLog(pd.concat(frames, ignore_index=True))

    def relabel(self, mapping, column: str = "alarm") -> AlarmLog:
        """Rename states (or the values of another column) with a dict or a function."""
        df = self._df.copy()
        df[column] = df[column].map(mapping) if callable(mapping) else df[column].replace(mapping)
        return self._new(df)

    def roll_up(self, hierarchy, level: str) -> AlarmLog:
        """Replace each state with its ancestor at a hierarchy level (see :class:`PlantHierarchy`)."""
        return hierarchy.roll_up(self, level)

    # ------------------------------------------------------------- matrices
    def time_grid(self, freq="1min", start=None, end=None) -> pd.DatetimeIndex:
        start = pd.Timestamp(start) if start is not None else self.start_time.floor(to_timedelta(freq))
        end = pd.Timestamp(end) if end is not None else self.end_time
        return pd.date_range(start, end, freq=to_timedelta(freq))

    def counts(self, freq="10min", by: str | None = None, start=None, end=None) -> pd.DataFrame | pd.Series:
        """Number of activations per time bin (``by=None``) or per bin and column value.

        >>> import pandas as pd
        >>> log = AlarmLog(pd.DataFrame({"alarm": ["a", "b", "a"], "start": [0, 30, 700]}))
        >>> log.counts("10min").tolist()
        [2, 1]
        """
        grid = self.time_grid(freq, start, end)
        bins = pd.cut(self._df["start"], bins=grid.append(pd.DatetimeIndex([grid[-1] + to_timedelta(freq)])),
                      right=False, labels=grid)
        if by is None:
            return self._df.groupby(bins, observed=False).size().rename("count")
        return self._df.groupby([bins, self._df[by]], observed=False).size().unstack(fill_value=0)

    def to_binary(self, freq="1min", mode: str = "active", alarms=None, start=None, end=None,
                  default_duration=None) -> pd.DataFrame:
        """Binary time × state matrix :math:`\\mathbf{B}`.

        Parameters
        ----------
        freq : time-like
            Bin width.
        mode : {"active", "activation"}
            ``"active"``: 1 while the alarm is active (needs end times, otherwise
            ``default_duration`` or one bin is used); ``"activation"``: 1 in the
            bin of each activation.
        alarms : list, optional
            Columns (states) in this order; default all states.
        """
        dt = to_timedelta(freq)
        grid = self.time_grid(freq, start, end)
        cols = list(alarms) if alarms is not None else self.alarms
        col_idx = {a: j for j, a in enumerate(cols)}
        B = np.zeros((len(grid), len(cols)), dtype=np.uint8)
        t0 = grid[0]
        df = self._df[self._df["alarm"].isin(cols)]
        if len(df) == 0:
            return pd.DataFrame(B, index=grid, columns=cols)
        s = ((df["start"] - t0) / dt).to_numpy().astype(float)
        j = df["alarm"].map(col_idx).to_numpy()
        if mode == "activation":
            i = np.floor(s).astype(int)
            ok = (i >= 0) & (i < len(grid))
            B[i[ok], j[ok]] = 1
        elif mode == "active":
            ends = df["end"]
            if default_duration is not None:
                ends = ends.fillna(df["start"] + to_timedelta(default_duration))
            e = ((ends - t0) / dt).to_numpy().astype(float)
            e = np.where(np.isnan(e), s + 1, e)
            i0 = np.clip(np.floor(s).astype(int), 0, len(grid))
            i1 = np.clip(np.ceil(e).astype(int), 0, len(grid))
            i1 = np.maximum(i1, np.minimum(i0 + 1, len(grid)))
            # difference array per column
            D = np.zeros((len(grid) + 1, len(cols)), dtype=np.int32)
            np.add.at(D, (i0, j), 1)
            np.add.at(D, (i1, j), -1)
            B = (np.cumsum(D[:-1], axis=0) > 0).astype(np.uint8)
        else:
            raise ValueError("mode must be 'active' or 'activation'")
        return pd.DataFrame(B, index=grid, columns=cols)

    def active_count(self, freq="10min", default_duration=None) -> pd.Series:
        """Number of simultaneously active (standing) alarms in each bin."""
        return self.to_binary(freq, "active", default_duration=default_duration).sum(axis=1).rename("active")

    # ------------------------------------------------------------- episodes
    def segment(self, gap="60s", use_end: bool = True, min_events: int = 1,
                normal_start: str | None = None) -> EpisodeSet:
        """Split the log into traces separated by quiet periods (thesis, ch. 5).

        A new trace starts when an activation comes more than ``gap`` after
        every earlier event has started (and, with ``use_end``, returned to
        normal).

        Parameters
        ----------
        gap : time-like
            Length of the quiet period that separates traces.
        use_end : bool
            Measure the quiet period from the latest return to normal.
        min_events : int
            Drop traces with fewer events.
        normal_start : str, optional
            Prepend a pseudo-state (e.g. ``"NORMAL"``) to every trace, so that
            mined sequences can start from normal operation.
        """
        gap = to_timedelta(gap)
        df = self._df
        if len(df) == 0:
            return EpisodeSet([])
        starts = df["start"].to_numpy()
        ends = df["end"].fillna(df["start"]).to_numpy() if use_end else starts
        cover = np.maximum.accumulate(np.maximum(starts, ends))
        new = np.zeros(len(df), dtype=bool)
        new[0] = True
        new[1:] = starts[1:] > cover[:-1] + gap.to_timedelta64()
        trace = np.cumsum(new) - 1
        return EpisodeSet.from_frame(df.assign(_trace=trace), by="_trace", min_events=min_events,
                                     normal_start=normal_start)

    def episodes(self, by: str = "trace", min_events: int = 1, label: str | None = None) -> EpisodeSet:
        """Group the events into episodes by a column (e.g. ``"trace"``, ``"fault_id"``, ``"flood"``)."""
        if by not in self._df:
            raise KeyError(f"no column {by!r}; use segment() to create traces")
        return EpisodeSet.from_frame(self._df[self._df[by].notna()], by=by, min_events=min_events, label=label)

    def sequence(self) -> list[str]:
        """The whole log as one sequence of states."""
        return self._df["alarm"].tolist()

    # --------------------------------------------------------------- summary
    def summary(self) -> pd.DataFrame:
        """Per-state summary: count, mean/median duration, first and last activation."""
        d = self._df.assign(duration=self.durations())
        g = d.groupby("alarm")
        out = pd.DataFrame({
            "tag": g["tag"].first(),
            "kind": g["kind"].first(),
            "priority": g["priority"].first(),
            "count": g.size(),
            "mean_duration_s": g["duration"].mean(),
            "median_duration_s": g["duration"].median(),
            "first": g["start"].min(),
            "last": g["start"].max(),
        })
        return out.sort_values("count", ascending=False)

    # --------------------------------------------------------- constructors
    @classmethod
    def from_transitions(cls, data: pd.DataFrame, *, time: str = "time", alarm: str = "alarm",
                         event: str = "event", activate=("ALM", "ALARM", "ACT", "ON"),
                         clear=("RTN", "NORMAL", "CLR", "OFF"), acknowledge=("ACK",),
                         action=("OPR", "ACTION", "OPERATOR"), keep: Sequence[str] = ()) -> AlarmLog:
        """Build intervals from a DCS export with one row per transition.

        Activation rows open an annunciation, return-to-normal rows close the
        last open annunciation of the same alarm, acknowledgement rows set the
        ``ack`` time and action rows become ``kind="action"`` events.

        >>> import pandas as pd
        >>> tr = pd.DataFrame({"time": [0, 5, 20, 30], "alarm": ["T.HI", "T.HI", "T.HI", "V1"],
        ...                    "event": ["ALM", "ACK", "RTN", "OPR"]})
        >>> AlarmLog.from_transitions(tr).to_frame()[["alarm", "kind"]].values.tolist()
        [['T.HI', 'alarm'], ['V1', 'action']]
        """
        df = data.copy()
        df["_t"] = _to_datetime(df[time]).values
        df = df.sort_values("_t", kind="stable")
        ev = df[event].astype(str).str.upper()
        act, clr, ack, opr = (set(x.upper() for x in s) for s in (activate, clear, acknowledge, action))
        open_: dict[str, int] = {}
        rows: list[dict[str, Any]] = []
        for (_, r), e in zip(df.iterrows(), ev):
            a = str(r[alarm])
            if e in act:
                if a in open_:  # implicit clear of a still-open annunciation
                    rows[open_[a]]["end"] = r["_t"]
                rec = {"alarm": a, "start": r["_t"], "end": pd.NaT, "ack": pd.NaT, "kind": "alarm"}
                rec.update({k: r[k] for k in keep})
                open_[a] = len(rows)
                rows.append(rec)
            elif e in clr:
                if a in open_:
                    rows[open_.pop(a)]["end"] = r["_t"]
            elif e in ack:
                if a in open_ and pd.isna(rows[open_[a]]["ack"]):
                    rows[open_[a]]["ack"] = r["_t"]
            elif e in opr:
                rec = {"alarm": a, "start": r["_t"], "end": pd.NaT, "ack": pd.NaT, "kind": "action"}
                rec.update({k: r[k] for k in keep})
                rows.append(rec)
        return cls(pd.DataFrame(rows, columns=["alarm", "start", "end", "ack", "kind", *keep]))

    @classmethod
    def from_timeseries(cls, X, limits, *, deadband=0.0, on_delay: int = 1, off_delay: int = 1,
                        index=None, priority=None) -> AlarmLog:
        """Generate annunciations from process data with limit checking.

        Parameters
        ----------
        X : pandas.DataFrame or array of shape (n, m)
            Process data. A DataFrame with a DatetimeIndex gives the times;
            otherwise ``index`` (or sample numbers as seconds) is used.
        limits : dict or MasterAlarmDatabase
            ``{column: {"HI": value, "LO": value, "HH": ..., "LL": ...}}``.
        deadband : float or dict
            Hysteresis: an alarm on a high limit clears when the value falls
            below ``limit - deadband`` (above ``limit + deadband`` for low
            limits). A dict gives it per column.
        on_delay, off_delay : int or dict
            Number of consecutive samples beyond (inside) the limit needed to
            raise (clear) the alarm: the delay-timers of ISA-18.2.
        priority : dict, optional
            ``{condition: priority}``, e.g. ``{"HH": 1, "HI": 2}``.
        """
        from .config import MasterAlarmDatabase  # local import (circular)

        if isinstance(limits, MasterAlarmDatabase):
            return limits.apply(X, index=index)
        if not isinstance(X, pd.DataFrame):
            X = pd.DataFrame(np.asarray(X))
        times = X.index if isinstance(X.index, pd.DatetimeIndex) else (
            pd.DatetimeIndex(index) if index is not None else pd.to_datetime(np.arange(len(X)), unit="s"))
        rows = []
        for col, conds in limits.items():
            x = X[col].to_numpy(dtype=float)
            db = deadband.get(col, 0.0) if isinstance(deadband, dict) else deadband
            n_on = on_delay.get(col, 1) if isinstance(on_delay, dict) else on_delay
            n_off = off_delay.get(col, 1) if isinstance(off_delay, dict) else off_delay
            for cond, lim in conds.items():
                if lim is None or (isinstance(lim, float) and np.isnan(lim)):
                    continue
                high = cond.upper().startswith("H")
                state = alarm_state(x, lim, high=high, deadband=db, on_delay=n_on, off_delay=n_off)
                for s, e in _runs(state):
                    rows.append({"tag": str(col), "condition": cond.upper(), "start": times[s],
                                 "end": times[e] if e < len(times) else pd.NaT,
                                 "priority": (priority or {}).get(cond.upper(), ""), "kind": "alarm"})
        return cls(pd.DataFrame(rows, columns=["tag", "condition", "start", "end", "priority", "kind"]))

    @classmethod
    def from_sequences(cls, sequences: Iterable[Sequence[str]], *, step="1s", gap="1h", start="2020-01-01",
                       labels=None) -> AlarmLog:
        """Lay out token sequences on a time axis (one event per ``step``, traces ``gap`` apart)."""
        step, gap = to_timedelta(step), to_timedelta(gap)
        t = pd.Timestamp(start)
        rows = []
        for i, seq in enumerate(sequences):
            for j, a in enumerate(seq):
                rows.append({"alarm": str(a), "start": t + j * step, "trace": i,
                             "fault": None if labels is None else labels[i]})
            t = t + len(seq) * step + gap
        return cls(pd.DataFrame(rows))


def alarm_state(x: np.ndarray, limit: float, *, high: bool = True, deadband: float = 0.0,
                on_delay: int = 1, off_delay: int = 1) -> np.ndarray:
    """Binary alarm state of one variable with deadband and on/off delay-timers.

    The alarm is raised after ``on_delay`` consecutive samples beyond the
    limit and cleared after ``off_delay`` consecutive samples inside the
    deadband-shifted limit.

    >>> import numpy as np
    >>> x = np.array([0, 1.2, 0.9, 1.3, 1.4, 0.7, 0.5])
    >>> alarm_state(x, 1.0).tolist()
    [0, 1, 0, 1, 1, 0, 0]
    >>> alarm_state(x, 1.0, deadband=0.2).tolist()
    [0, 1, 1, 1, 1, 0, 0]
    >>> alarm_state(x, 1.0, on_delay=2).tolist()
    [0, 0, 0, 0, 1, 0, 0]
    """
    x = np.asarray(x, dtype=float)
    if high:
        raw_set, raw_reset = x > limit, x <= limit - deadband
    else:
        raw_set, raw_reset = x < limit, x >= limit + deadband
    set_ = _consecutive(raw_set, max(int(on_delay), 1))
    reset = _consecutive(raw_reset, max(int(off_delay), 1))
    sig = np.full(len(x), np.nan)
    sig[reset] = 0.0
    sig[set_] = 1.0
    return pd.Series(sig).ffill().fillna(0).to_numpy().astype(np.uint8)


def _consecutive(b: np.ndarray, n: int) -> np.ndarray:
    """True where the last ``n`` samples (inclusive) are all True."""
    if n <= 1:
        return b.copy()
    c = np.cumsum(np.concatenate([[0], b.astype(int)]))
    out = np.zeros(len(b), dtype=bool)
    out[n - 1:] = (c[n:] - c[:-n]) == n
    return out


def _runs(state: np.ndarray) -> list[tuple[int, int]]:
    """(start, end) index pairs of the runs of ones; ``end`` is the first index after the run."""
    d = np.diff(np.concatenate([[0], state.astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


# --------------------------------------------------------------------------- episodes
@dataclass
class Episode:
    """A trace or an alarm flood: states with activation (and end) times.

    Attributes
    ----------
    states : list of str
    times : pandas.DatetimeIndex
    ends : pandas.DatetimeIndex
    label : object
        Optional class (fault, flood type).
    meta : dict
    """

    states: list
    times: pd.DatetimeIndex
    ends: pd.DatetimeIndex | None = None
    label: Any = None
    meta: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.states)

    @property
    def start(self) -> pd.Timestamp:
        return self.times[0]

    @property
    def end(self) -> pd.Timestamp:
        e = self.ends.max() if self.ends is not None and len(self.ends) and not pd.isna(self.ends.max()) else None
        return max(self.times[-1], e) if e is not None else self.times[-1]

    @property
    def duration(self) -> float:
        return (self.end - self.start).total_seconds()

    def offsets(self) -> np.ndarray:
        """Activation times in seconds from the first activation."""
        return np.asarray((self.times - self.times[0]).total_seconds(), dtype=float)

    def head(self, k: int) -> Episode:
        """The first ``k`` events."""
        return Episode(self.states[:k], self.times[:k], None if self.ends is None else self.ends[:k],
                       self.label, dict(self.meta))

    def until(self, seconds: float) -> Episode:
        """The events activated within ``seconds`` from the start."""
        k = int(np.searchsorted(self.offsets(), seconds, side="right"))
        return self.head(max(k, 1))

    def unique(self) -> Episode:
        """Keep the first activation of each state (removes repeats and chattering)."""
        seen, keep = set(), []
        for i, s in enumerate(self.states):
            if s not in seen:
                seen.add(s)
                keep.append(i)
        return Episode([self.states[i] for i in keep], self.times[keep],
                       None if self.ends is None else self.ends[keep], self.label, dict(self.meta))


class EpisodeSet:
    """A collection of :class:`Episode` objects (traces, floods, fault scenarios).

    Examples
    --------
    >>> es = EpisodeSet.from_sequences([["a", "b"], ["a", "c", "b"]], labels=["F1", "F2"])
    >>> len(es), es.alphabet, es.labels
    (2, ['a', 'b', 'c'], ['F1', 'F2'])
    """

    def __init__(self, episodes: Iterable[Episode]):
        self.episodes = list(episodes)

    def __len__(self) -> int:
        return len(self.episodes)

    def __iter__(self):
        return iter(self.episodes)

    def __getitem__(self, i):
        if isinstance(i, (slice, list, np.ndarray)):
            idx = range(len(self))[i] if isinstance(i, slice) else (
                np.flatnonzero(i) if np.asarray(i).dtype == bool else i)
            return EpisodeSet([self.episodes[j] for j in idx])
        return self.episodes[i]

    def __repr__(self) -> str:
        if not self.episodes:
            return "EpisodeSet(empty)"
        lens = [len(e) for e in self.episodes]
        lab = f", {len(set(self.labels))} labels" if any(lab is not None for lab in self.labels) else ""
        return (f"EpisodeSet({len(self)} episodes, {len(self.alphabet)} states, "
                f"length {min(lens)}–{max(lens)} (median {int(np.median(lens))}){lab})")

    @property
    def sequences(self) -> list[list[str]]:
        return [list(e.states) for e in self.episodes]

    @property
    def labels(self) -> list:
        return [e.label for e in self.episodes]

    @property
    def alphabet(self) -> list[str]:
        return sorted({s for e in self.episodes for s in e.states})

    def lengths(self) -> np.ndarray:
        return np.array([len(e) for e in self.episodes])

    def durations(self) -> np.ndarray:
        return np.array([e.duration for e in self.episodes])

    def filter(self, *, min_length: int = 1, max_length: int | None = None, labels=None,
               mask=None) -> EpisodeSet:
        keep = []
        for i, e in enumerate(self.episodes):
            ok = len(e) >= min_length and (max_length is None or len(e) <= max_length)
            ok &= labels is None or e.label in set(labels)
            ok &= mask is None or bool(mask[i])
            if ok:
                keep.append(e)
        return EpisodeSet(keep)

    def with_labels(self, labels) -> EpisodeSet:
        return EpisodeSet([Episode(e.states, e.times, e.ends, lab, dict(e.meta))
                           for e, lab in zip(self.episodes, labels)])

    def map(self, func) -> EpisodeSet:
        """Apply ``func(Episode) -> Episode`` to every episode."""
        return EpisodeSet([func(e) for e in self.episodes])

    def to_log(self) -> AlarmLog:
        rows = []
        for i, e in enumerate(self.episodes):
            for j, s in enumerate(e.states):
                rows.append({"alarm": s, "start": e.times[j],
                             "end": e.ends[j] if e.ends is not None else pd.NaT, "trace": i, "label": e.label})
        return AlarmLog(pd.DataFrame(rows))

    @classmethod
    def from_frame(cls, df: pd.DataFrame, by: str, min_events: int = 1, label: str | None = None,
                   normal_start: str | None = None) -> EpisodeSet:
        eps = []
        for key, g in df.groupby(by, sort=True):
            if len(g) < min_events:
                continue
            g = g.sort_values("start", kind="stable")
            states = g["alarm"].tolist()
            times = pd.DatetimeIndex(g["start"])
            ends = pd.DatetimeIndex(g["end"])
            if normal_start is not None:
                states = [normal_start] + states
                times = pd.DatetimeIndex([times[0]]).append(times)
                ends = pd.DatetimeIndex([times[0]]).append(ends)
            lab = None
            if label is not None and label in g:
                vals = g[label].dropna()
                lab = vals.mode().iloc[0] if len(vals) else None
            meta = {"key": key}
            eps.append(Episode(states, times, ends, lab, meta))
        return cls(eps)

    @classmethod
    def from_sequences(cls, sequences, labels=None, step="1s", start="2020-01-01") -> EpisodeSet:
        step = to_timedelta(step)
        eps = []
        for i, seq in enumerate(sequences):
            seq = list(seq)
            times = pd.DatetimeIndex([pd.Timestamp(start) + k * step for k in range(len(seq))])
            eps.append(Episode([str(s) for s in seq], times, None, None if labels is None else labels[i]))
        return cls(eps)


def as_sequences(X) -> list[list[str]]:
    """Accept an EpisodeSet, a list of Episodes or a list of token sequences."""
    if isinstance(X, EpisodeSet):
        return X.sequences
    if isinstance(X, AlarmLog):
        return [X.sequence()]
    out = []
    for x in X:
        out.append(list(x.states) if isinstance(x, Episode) else [str(t) for t in x])
    return out


def as_episodes(X) -> list[Episode]:
    """Accept an EpisodeSet, a list of Episodes or token sequences (unit time steps)."""
    if isinstance(X, EpisodeSet):
        return X.episodes
    if len(X) and isinstance(X[0], Episode):
        return list(X)
    return EpisodeSet.from_sequences(X).episodes
