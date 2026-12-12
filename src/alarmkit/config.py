"""Alarm configuration: the master alarm database and the plant hierarchy.

The *master alarm database* (MAD) holds the rationalised definition of each
alarm (limit, deadband, delay-timers, priority, consequence, corrective
action, allowable response time). It generates alarms from process data and
audits the configuration running in the control system. The *plant
hierarchy* places every tag in the ISA-95 structure (area, production unit,
unit), so that alarms can be analysed at any level.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .log import AlarmLog, _runs, alarm_state

__all__ = ["MasterAlarmDatabase", "PlantHierarchy", "priority_from_matrix", "ISA_PRIORITY_MATRIX"]

MAD_COLUMNS = ["alarm", "tag", "condition", "limit", "deadband", "on_delay", "off_delay", "priority",
               "consequence", "corrective_action", "response_time", "severity", "unit"]


class MasterAlarmDatabase:
    """Rationalised alarm definitions (the alarm philosophy in table form).

    Parameters
    ----------
    data : pandas.DataFrame
        One row per alarm with at least ``tag``, ``condition`` and ``limit``.
        Optional columns: ``deadband`` (engineering units), ``on_delay`` and
        ``off_delay`` (samples), ``priority``, ``consequence``,
        ``corrective_action``, ``response_time`` (s), ``severity``, ``unit``.

    Examples
    --------
    >>> mad = MasterAlarmDatabase.from_limits({"T": {"HI": 80, "HH": 95}}, deadband=2)
    >>> mad.to_frame()[["alarm", "limit", "deadband"]].values.tolist()
    [['T.HI', 80.0, 2.0], ['T.HH', 95.0, 2.0]]
    """

    def __init__(self, data: pd.DataFrame):
        df = pd.DataFrame(data).copy()
        if "tag" not in df or "condition" not in df or "limit" not in df:
            raise ValueError("a master alarm database needs 'tag', 'condition' and 'limit' columns")
        df["tag"] = df["tag"].astype(str)
        df["condition"] = df["condition"].astype(str).str.upper()
        if "alarm" not in df:
            df["alarm"] = df["tag"] + "." + df["condition"]
        defaults = {"deadband": 0.0, "on_delay": 1, "off_delay": 1, "priority": "", "consequence": "",
                    "corrective_action": "", "response_time": np.nan, "severity": "", "unit": ""}
        for k, v in defaults.items():
            if k not in df:
                df[k] = v
        df["limit"] = df["limit"].astype(float)
        df["deadband"] = df["deadband"].fillna(0.0).astype(float)
        df["on_delay"] = df["on_delay"].fillna(1).astype(int)
        df["off_delay"] = df["off_delay"].fillna(1).astype(int)
        extra = [c for c in df.columns if c not in MAD_COLUMNS]
        self._df = df[MAD_COLUMNS + extra].reset_index(drop=True)

    def __len__(self) -> int:
        return len(self._df)

    def __repr__(self) -> str:
        return f"MasterAlarmDatabase({len(self)} alarms on {self._df['tag'].nunique()} tags)"

    def to_frame(self) -> pd.DataFrame:
        return self._df.copy()

    @property
    def alarms(self) -> list[str]:
        return self._df["alarm"].tolist()

    def get(self, alarm: str) -> pd.Series:
        return self._df.set_index("alarm").loc[alarm]

    def update(self, alarm: str, **values) -> MasterAlarmDatabase:
        """Return a copy with changed attributes of one alarm."""
        df = self._df.copy()
        m = df["alarm"] == alarm
        if not m.any():
            raise KeyError(alarm)
        for k, v in values.items():
            df.loc[m, k] = v
        return MasterAlarmDatabase(df)

    @classmethod
    def from_limits(cls, limits: dict, *, deadband=0.0, on_delay=1, off_delay=1, priority=None,
                    **attributes) -> MasterAlarmDatabase:
        """Build from ``{tag: {"HI": value, "LO": value, ...}}``."""
        rows = []
        for tag, conds in limits.items():
            for cond, lim in conds.items():
                if lim is None or (isinstance(lim, float) and np.isnan(lim)):
                    continue
                rows.append({"tag": str(tag), "condition": cond.upper(), "limit": float(lim),
                             "deadband": deadband.get(tag, 0.0) if isinstance(deadband, dict) else deadband,
                             "on_delay": on_delay.get(tag, 1) if isinstance(on_delay, dict) else on_delay,
                             "off_delay": off_delay.get(tag, 1) if isinstance(off_delay, dict) else off_delay,
                             "priority": (priority or {}).get(cond.upper(), ""), **attributes})
        return cls(pd.DataFrame(rows))

    @classmethod
    def from_normal_operation(cls, X: pd.DataFrame, *, quantile: float = 0.995, margin: float = 0.0,
                              conditions=("LO", "HI"), deadband_fraction: float = 0.0,
                              columns=None) -> MasterAlarmDatabase:
        """Place limits at quantiles of normal-operation data (the simple practice
        of the thesis, ch. 4: the extrema of fault-free simulations become limits).

        Parameters
        ----------
        X : DataFrame
            Normal-operation data.
        quantile : float
            ``HI`` at the ``quantile``, ``LO`` at ``1 - quantile``.
        margin : float
            Extra margin as a fraction of the observed range.
        deadband_fraction : float
            Deadband as a fraction of the observed range.
        """
        rows = []
        cols = columns if columns is not None else X.columns
        for c in cols:
            x = X[c].to_numpy(dtype=float)
            rng = np.nanmax(x) - np.nanmin(x)
            db = deadband_fraction * rng
            if "HI" in conditions:
                rows.append({"tag": str(c), "condition": "HI", "deadband": db,
                             "limit": np.nanquantile(x, quantile) + margin * rng})
            if "LO" in conditions:
                rows.append({"tag": str(c), "condition": "LO", "deadband": db,
                             "limit": np.nanquantile(x, 1 - quantile) - margin * rng})
        return cls(pd.DataFrame(rows))

    def limits(self) -> dict:
        """``{tag: {condition: limit}}``."""
        out: dict = {}
        for _, r in self._df.iterrows():
            out.setdefault(r["tag"], {})[r["condition"]] = r["limit"]
        return out

    def apply(self, X, index=None) -> AlarmLog:
        """Generate the alarm log that this configuration raises on process data ``X``."""
        if not isinstance(X, pd.DataFrame):
            X = pd.DataFrame(np.asarray(X))
            X.columns = [str(c) for c in X.columns]
        times = X.index if isinstance(X.index, pd.DatetimeIndex) else (
            pd.DatetimeIndex(index) if index is not None else pd.to_datetime(np.arange(len(X)), unit="s"))
        cols = {str(c): c for c in X.columns}
        rows = []
        for _, r in self._df.iterrows():
            if r["tag"] not in cols:
                continue
            x = X[cols[r["tag"]]].to_numpy(dtype=float)
            high = r["condition"].startswith("H")
            state = alarm_state(x, r["limit"], high=high, deadband=r["deadband"], on_delay=r["on_delay"],
                                off_delay=r["off_delay"])
            for s, e in _runs(state):
                rows.append({"alarm": r["alarm"], "tag": r["tag"], "condition": r["condition"], "start": times[s],
                             "end": times[e] if e < len(times) else pd.NaT, "priority": r["priority"],
                             "kind": "alarm", "unit": r["unit"]})
        return AlarmLog(pd.DataFrame(rows, columns=["alarm", "tag", "condition", "start", "end", "priority",
                                                     "kind", "unit"]))

    def audit(self, running: MasterAlarmDatabase | pd.DataFrame,
              attributes=("limit", "deadband", "on_delay", "off_delay", "priority"), rtol: float = 1e-9) -> pd.DataFrame:
        """Compare the running (DCS) configuration with the master database.

        Returns one row per deviating attribute: ``alarm``, ``attribute``,
        ``master``, ``running``. Alarms missing from either side are reported
        with attribute ``"<missing>"``. The daily count of deviations is the
        enforcement metric of the thesis (ch. 2, Fig. 2.16).
        """
        run = running.to_frame() if isinstance(running, MasterAlarmDatabase) else MasterAlarmDatabase(running).to_frame()
        a = self._df.set_index("alarm")
        b = run.set_index("alarm")
        rows = []
        for al in sorted(set(a.index) | set(b.index)):
            if al not in b.index:
                rows.append({"alarm": al, "attribute": "<missing>", "master": "defined", "running": "absent"})
                continue
            if al not in a.index:
                rows.append({"alarm": al, "attribute": "<missing>", "master": "absent", "running": "defined"})
                continue
            for att in attributes:
                va, vb = a.at[al, att], b.at[al, att]
                same = (np.isclose(float(va), float(vb), rtol=rtol, atol=0) if _isnum(va) and _isnum(vb)
                        else str(va) == str(vb))
                if not same:
                    rows.append({"alarm": al, "attribute": att, "master": va, "running": vb})
        return pd.DataFrame(rows, columns=["alarm", "attribute", "master", "running"])


def _isnum(v) -> bool:
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


# ISA-18.2 style priority matrix: rows = severity of the consequence,
# columns = maximum time to respond (minutes). Values: 1 = highest.
ISA_PRIORITY_MATRIX = pd.DataFrame(
    [[3, 3, 3, 3], [2, 2, 3, 3], [1, 1, 2, 3]],
    index=["minor", "major", "severe"],
    columns=["<3 min", "3-10 min", "10-30 min", ">30 min"],
)


def priority_from_matrix(severity, response_time_min, matrix: pd.DataFrame | None = None):
    """Priority from consequence severity and allowable response time.

    >>> priority_from_matrix("severe", 5), priority_from_matrix("minor", 1)
    (1, 3)
    """
    M = ISA_PRIORITY_MATRIX if matrix is None else matrix
    t = float(response_time_min)
    col = 0 if t < 3 else 1 if t < 10 else 2 if t <= 30 else 3
    return int(M.loc[str(severity).lower()].iloc[col])


class PlantHierarchy:
    """ISA-95 style hierarchy of the plant (area → production unit → unit → tag).

    Parameters
    ----------
    data : pandas.DataFrame or dict
        A frame with a ``tag`` column and one column per level, or a dict
        ``{tag: (level_1, level_2, ...)}`` together with ``levels``.
    levels : list of str
        Level names from the top down (default ``["area", "punit", "unit"]``).

    Examples
    --------
    >>> h = PlantHierarchy({"TI1": ("A", "R1"), "PI2": ("A", "C1")}, levels=["area", "punit"])
    >>> h.of("TI1.HI", "punit"), h.of("PI2", "area")
    ('R1', 'A')
    """

    def __init__(self, data, levels=None):
        if isinstance(data, dict):
            levels = list(levels or ["area", "punit", "unit"][: len(next(iter(data.values())))])
            df = pd.DataFrame([(k, *v) for k, v in data.items()], columns=["tag", *levels])
        else:
            df = pd.DataFrame(data).copy()
            levels = list(levels or [c for c in df.columns if c != "tag"])
        df["tag"] = df["tag"].astype(str)
        self.levels = levels
        self._df = df[["tag", *levels]].drop_duplicates("tag").reset_index(drop=True)
        self._map = {lev: dict(zip(self._df["tag"], self._df[lev].astype(str))) for lev in levels}

    def __repr__(self) -> str:
        sizes = ", ".join(f"{lev}: {self._df[lev].nunique()}" for lev in self.levels)
        return f"PlantHierarchy({len(self._df)} tags; {sizes})"

    def to_frame(self) -> pd.DataFrame:
        return self._df.copy()

    def tag_of(self, state: str) -> str:
        if state in self._map[self.levels[0]]:
            return state
        return state.rsplit(".", 1)[0]

    def of(self, state: str, level: str) -> str:
        """Ancestor of a state (or tag) at a level; ``level="tag"`` returns the tag."""
        tag = self.tag_of(state)
        if level == "tag":
            return tag
        if level in ("alarm", "state"):
            return state
        return self._map[level].get(tag, "?")

    def up(self, name: str, from_level: str, to_level: str) -> str:
        """Ancestor at ``to_level`` of a node named at ``from_level`` (a state, tag or a level value)."""
        if from_level in ("alarm", "state", "tag"):
            return self.of(name, to_level)
        if to_level in ("alarm", "state", "tag"):
            raise ValueError("cannot go down the hierarchy")
        key = (from_level, to_level)
        if not hasattr(self, "_up"):
            self._up = {}
        if key not in self._up:
            self._up[key] = dict(zip(self._df[from_level].astype(str), self._df[to_level].astype(str)))
        return self._up[key].get(str(name), "?")

    def roll_up(self, log: AlarmLog, level: str) -> AlarmLog:
        """Replace every state of a log with its ancestor at ``level``."""
        df = log.to_frame()
        df["alarm"] = [self.of(t, level) if k in ("alarm", "warning") else a
                       for t, a, k in zip(df["tag"], df["alarm"], df["kind"])]
        return AlarmLog(df)

    def annotate(self, log: AlarmLog) -> AlarmLog:
        """Add one column per hierarchy level to a log."""
        df = log.to_frame()
        for lev in self.levels:
            df[lev] = [self._map[lev].get(t, "?") for t in df["tag"]]
        return AlarmLog(df)

    def children(self, level: str, name: str, child_level: str) -> list[str]:
        d = self._df[self._df[level].astype(str) == str(name)]
        return sorted(d[child_level].astype(str).unique().tolist()) if child_level != "tag" else sorted(d["tag"])
