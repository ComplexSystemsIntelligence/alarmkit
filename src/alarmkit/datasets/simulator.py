"""A dynamic plant simulator that produces process data, alarms and operator actions.

The simulated plant is a reaction–separation–purification flowsheet with a
gas recycle, in the spirit of the vinyl-acetate benchmark used in Dörgő's
thesis, but written in Python and reduced to deviation-variable dynamics so
that weeks of operation run in seconds. Every event of the resulting alarm log
carries the ground truth (the active fault), so that all supervised alarm
management tasks can be scored.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..config import MasterAlarmDatabase, PlantHierarchy
from ..log import AlarmLog

__all__ = ["PlantSimulator", "SimulationResult", "PLANT_VARIABLES", "PLANT_FAULTS"]

# name, description, unit, nominal, scale, tau [s], noise, integrating, area, production unit
PLANT_VARIABLES = [
    ("FT.L", "Feed tank level", "%", 60.0, 6.0, 1, 0.05, True, "A100", "Feed tank"),
    ("FT.F", "Fresh feed flow", "t/h", 20.0, 1.0, 60, 0.10, False, "A100", "Feed tank"),
    ("MX.F", "Mixer outlet flow", "t/h", 30.0, 1.5, 90, 0.10, False, "A100", "Mixer"),
    ("MX.T", "Mixer temperature", "degC", 45.0, 2.0, 120, 0.10, False, "A100", "Mixer"),
    ("PH.T", "Preheater outlet temperature", "degC", 150.0, 3.0, 150, 0.10, False, "A100", "Preheater"),
    ("R.T", "Reactor temperature", "degC", 160.0, 2.0, 240, 0.08, False, "A100", "Reactor"),
    ("R.P", "Reactor pressure", "bar", 8.0, 0.25, 120, 0.10, False, "A100", "Reactor"),
    ("R.L", "Reactor level", "%", 50.0, 5.0, 1, 0.05, True, "A100", "Reactor"),
    ("R.X", "Conversion", "%", 85.0, 2.0, 300, 0.08, False, "A100", "Reactor"),
    ("R.CWT", "Coolant return temperature", "degC", 40.0, 2.0, 180, 0.10, False, "A100", "Reactor"),
    ("CL.T", "Cooler outlet temperature", "degC", 45.0, 2.0, 150, 0.10, False, "A200", "Cooler"),
    ("SP.L", "Separator level", "%", 50.0, 5.0, 1, 0.05, True, "A200", "Separator"),
    ("SP.P", "Separator pressure", "bar", 7.0, 0.25, 90, 0.10, False, "A200", "Separator"),
    ("SP.T", "Separator temperature", "degC", 45.0, 2.0, 120, 0.10, False, "A200", "Separator"),
    ("K.P", "Compressor discharge pressure", "bar", 9.0, 0.3, 60, 0.10, False, "A200", "Compressor"),
    ("K.T", "Compressor exit temperature", "degC", 80.0, 3.0, 120, 0.10, False, "A200", "Compressor"),
    ("K.I", "Compressor motor current", "A", 120.0, 5.0, 30, 0.35, False, "A200", "Compressor"),
    ("RC.F", "Gas recycle flow", "t/h", 10.0, 0.8, 60, 0.10, False, "A200", "Compressor"),
    ("CO.P", "Column pressure", "bar", 1.5, 0.08, 90, 0.10, False, "A300", "Column"),
    ("CO.TT", "Column top temperature", "degC", 72.0, 2.0, 180, 0.08, False, "A300", "Column"),
    ("CO.BT", "Column bottom temperature", "degC", 118.0, 2.0, 240, 0.08, False, "A300", "Reboiler"),
    ("CO.BL", "Column bottom level", "%", 50.0, 5.0, 1, 0.05, True, "A300", "Reboiler"),
    ("CO.RF", "Reflux flow", "t/h", 12.0, 0.8, 60, 0.10, False, "A300", "Condenser"),
    ("CO.X", "Product purity", "%", 99.5, 0.15, 300, 0.08, False, "A300", "Column"),
    ("DC.L", "Decanter level", "%", 50.0, 5.0, 1, 0.05, True, "A300", "Decanter"),
    ("DC.T", "Decanter temperature", "degC", 40.0, 1.5, 150, 0.10, False, "A300", "Decanter"),
]
_V = [v[0] for v in PLANT_VARIABLES]
_I = {n: i for i, n in enumerate(_V)}

# manipulated variables (valve positions / duties): name, controlled variable, Kc, Ki
_MV = [
    ("FV-101", "FT.F", 0.4, 0.05),   # 0 feed valve
    ("LV-101", "FT.L", 1.5, 0.004),  # 1 tank supply valve
    ("TV-201", "PH.T", 0.4, 0.02),   # 2 preheater duty
    ("TV-301", "R.T", 0.6, 0.02),    # 3 reactor coolant valve
    ("LV-301", "R.L", 1.5, 0.004),   # 4 reactor outlet valve
    ("LV-401", "SP.L", 1.5, 0.004),  # 5 separator liquid valve
    ("SC-501", "K.P", 0.5, 0.05),    # 6 compressor speed
    ("TV-601", "CO.BT", 0.5, 0.02),  # 7 reboiler duty
    ("LV-601", "CO.BL", 1.5, 0.004), # 8 bottoms valve
    ("FV-701", "CO.RF", 0.4, 0.05),  # 9 reflux pump / valve
    ("LV-801", "DC.L", 1.5, 0.004),  # 10 decanter aqueous valve
]
_MVI = {m[0]: i for i, m in enumerate(_MV)}

# couplings between measured deviations: (target, source, gain)
_G = [
    ("FT.L", "FT.F", -1.0),
    ("MX.F", "FT.F", 0.7), ("MX.F", "RC.F", 0.4),
    ("MX.T", "FT.F", -0.3), ("MX.T", "K.T", 0.3),
    ("PH.T", "MX.T", 0.5), ("PH.T", "MX.F", -0.4),
    ("R.T", "PH.T", 0.4), ("R.T", "R.X", 0.3), ("R.T", "R.CWT", 0.4),
    ("R.X", "R.T", 0.5), ("R.X", "MX.F", -0.4),
    ("R.P", "R.T", 0.5), ("R.P", "MX.F", 0.3), ("R.P", "SP.P", 0.3),
    ("R.L", "MX.F", 1.0),
    ("R.CWT", "R.T", 0.5),
    ("CL.T", "R.T", 0.4),
    ("SP.T", "CL.T", 0.8),
    ("SP.P", "SP.T", 0.4), ("SP.P", "R.P", 0.4),
    ("SP.L", "R.L", 0.2),
    ("K.P", "SP.P", 0.3),
    ("K.T", "K.P", 0.5), ("K.T", "SP.T", 0.3),
    ("K.I", "K.P", 0.3),
    ("RC.F", "SP.P", 0.3),
    ("CO.P", "CO.TT", 0.4),
    ("CO.TT", "CO.BT", 0.5), ("CO.TT", "CO.RF", -0.6),
    ("CO.X", "CO.TT", -0.5), ("CO.X", "CO.RF", 0.4), ("CO.X", "CO.BT", 0.2),
    ("DC.L", "CO.TT", 0.3), ("DC.L", "CO.RF", -0.5),
    ("DC.T", "CO.TT", 0.6),
]
# effect of manipulated variables on measured deviations: (target, mv, gain)
_H = [
    ("FT.F", "FV-101", 1.0),
    ("FT.L", "LV-101", 1.0),
    ("PH.T", "TV-201", 1.0),
    ("R.T", "TV-301", -1.0), ("R.CWT", "TV-301", -0.3),
    ("R.L", "LV-301", -1.0),
    ("SP.L", "LV-301", 0.8), ("SP.L", "LV-401", -1.0),
    ("K.P", "SC-501", 1.0), ("SP.P", "SC-501", -0.5), ("K.I", "SC-501", 0.8), ("RC.F", "SC-501", 0.7),
    ("CO.BT", "TV-601", 0.8), ("CO.BT", "LV-401", -0.3), ("CO.TT", "LV-401", 0.2), ("CO.P", "LV-401", 0.2),
    ("CO.BL", "LV-401", 1.0), ("CO.BL", "LV-601", -1.0),
    ("CO.RF", "FV-701", 1.0),
    ("DC.L", "LV-401", 0.4), ("DC.L", "LV-801", -1.0),
]

# id, name, kind, target, value, median duration [min], operator action
PLANT_FAULTS = [
    (1, "Feed valve stuck closed", "stuck", "FV-101", -3.5, 20, "OP.FEED_BYPASS"),
    (2, "Preheater duty stuck high", "stuck", "TV-201", 3.0, 20, "OP.PH_MANUAL"),
    (3, "Reactor coolant valve stuck closed", "stuck", "TV-301", -2.5, 15, "OP.COOLANT_BYPASS"),
    (4, "Separator liquid valve stuck closed", "stuck", "LV-401", -3.0, 15, "OP.SP_DRAIN"),
    (5, "Compressor trip", "stuck", "SC-501", -4.0, 12, "OP.K_RESTART"),
    (6, "Reboiler fouling", "ramp", "CO.BT", -0.35, 60, "OP.REBOILER_SWITCH"),
    (7, "Reflux pump trip", "stuck", "FV-701", -3.5, 15, "OP.REFLUX_SPARE_PUMP"),
    (8, "Reactor temperature sensor bias", "bias", "R.T", 3.0, 30, "OP.RT_SENSOR_CHECK"),
    (9, "Cooler fouling", "ramp", "CL.T", 0.10, 60, "OP.COOLER_CLEAN"),
    (10, "Decanter valve stuck open", "stuck", "LV-801", 3.0, 15, "OP.DC_MANUAL"),
    (11, "Coolant supply temperature high", "step", "R.CWT", 4.0, 40, "OP.UTILITY_CALL"),
]

_CRITICAL = {"FT.L", "R.T", "R.P", "SP.L", "K.P", "CO.BL"}
_CONSOLE = {"A100": "C1", "A200": "C2", "A300": "C2"}
_CONSEQ = {
    "FT.L": ("Pump cavitation / tank overflow", "Check supply valve LV-101, switch to manual"),
    "R.T": ("Runaway or quench of the reactor, catalyst damage", "Check coolant TV-301, reduce feed"),
    "R.P": ("Relief valve lift", "Reduce feed, check compressor"),
    "SP.L": ("Liquid carry-over to compressor", "Open LV-401 manually, check column feed"),
    "K.P": ("Loss of gas recycle", "Restart compressor, check anti-surge"),
    "CO.BL": ("Reboiler dry-out / column flooding", "Check bottoms valve LV-601"),
}


@dataclass
class SimulationResult:
    """Output of :meth:`PlantSimulator.run`.

    Attributes
    ----------
    X : DataFrame
        Measured process variables (DatetimeIndex).
    log : AlarmLog
        Alarms, operator actions and shelving events with ground-truth columns
        ``fault_id`` (0 = normal) and ``fault``, the ``console`` (operator
        position), ``area`` and ``unit``.
    faults : DataFrame
        One row per fault: ``fault_id``, ``fault``, ``start``, ``end``,
        ``action_time``.
    mad : MasterAlarmDatabase
        The configuration that raised the alarms.
    hierarchy : PlantHierarchy
    modes : Series
        Operating mode of each sample (``"low"``, ``"normal"``, ``"high"``).
    labels : Series
        Fault id of each sample (0 = normal).
    """

    X: pd.DataFrame
    log: AlarmLog
    faults: pd.DataFrame
    mad: MasterAlarmDatabase
    hierarchy: PlantHierarchy
    modes: pd.Series
    labels: pd.Series
    info: dict = field(default_factory=dict)
    surges: pd.DataFrame | None = None

    def fault_names(self) -> dict:
        return {f[0]: f[1] for f in PLANT_FAULTS} | {0: "Normal operation"}


class PlantSimulator:
    """Reaction–separation–purification plant with alarms and an operator model.

    Parameters
    ----------
    days : float
        Simulated operating time.
    dt : float
        Sampling time in seconds.
    fault_interval : float
        Mean time between faults in hours (exponential inter-arrival).
    faults : list of int, optional
        Fault ids that may occur (default: all eleven, see ``PLANT_FAULTS``).
    mode_interval : float
        Mean time between operating-mode changes in hours (0 disables modes).
    operator_skill : float
        Probability that the operator recognises a fault and acts on it.
    margin : float
        Distance of the HI/LO limits from the extrema of a fault-free reference
        day, as a fraction of its range (HH/LL: two ranges).
    state_based : bool
        Use mode-dependent limits for the throughput-sensitive variables
        (``FT.F``, ``MX.F``), as a rationalised system with state-based
        alarming would; otherwise their fixed limits raise a burst of
        alarms at every mode change.
    nuisance : bool
        Configure the alarm artefacts of a non-rationalised system: a
        chattering alarm (no deadband on a noisy motor current), a standing
        alarm (a limit inside the normal range) and a redundant limit pair.
    random_state : int
        Seed; the same seed always gives the same plant history.

    Examples
    --------
    >>> res = PlantSimulator(days=1, random_state=0).run()
    >>> res.X.shape[1], "fault_id" in res.log.columns
    (26, True)
    """

    def __init__(self, days: float = 7.0, dt: float = 5.0, fault_interval: float = 3.0, faults=None,
                 mode_interval: float = 12.0, operator_skill: float = 0.75, nuisance: bool = True,
                 margin: float = 0.3, state_based: bool = False, start: str = "2025-03-03 06:00",
                 random_state: int | None = 0):
        self.days = days
        self.margin = margin
        self.state_based = state_based
        self.dt = dt
        self.fault_interval = fault_interval
        self.faults = faults
        self.mode_interval = mode_interval
        self.operator_skill = operator_skill
        self.nuisance = nuisance
        self.start = start
        self.random_state = random_state

    # ----------------------------------------------------------------- model
    @staticmethod
    def hierarchy() -> PlantHierarchy:
        """ISA-95 hierarchy: area → production unit → tag."""
        return PlantHierarchy(pd.DataFrame({"tag": _V, "area": [v[8] for v in PLANT_VARIABLES],
                                            "punit": [v[9] for v in PLANT_VARIABLES]}), levels=["area", "punit"])

    @staticmethod
    def variables() -> pd.DataFrame:
        return pd.DataFrame(PLANT_VARIABLES, columns=["tag", "description", "unit", "nominal", "scale", "tau",
                                                      "noise", "integrating", "area", "punit"])

    @staticmethod
    def fault_table() -> pd.DataFrame:
        return pd.DataFrame(PLANT_FAULTS, columns=["fault_id", "fault", "kind", "target", "magnitude",
                                                   "median_min", "action"])

    def _matrices(self):
        n, p = len(_V), len(_MV)
        G = np.zeros((n, n))
        H = np.zeros((n, p))
        for t, s, g in _G:
            G[_I[t], _I[s]] = g
        for t, m, g in _H:
            if m in _MVI:
                H[_I[t], _MVI[m]] = g
        tau = np.array([v[5] for v in PLANT_VARIABLES], dtype=float)
        a = np.exp(-self.dt / tau)
        integ = np.array([v[7] for v in PLANT_VARIABLES])
        a[integ] = 1.0
        kint = np.where(integ, 0.02 * self.dt / 10.0, 0.0)
        return G, H, a, integ, kint

    # ------------------------------------------------------------------ run
    def _schedule(self, rng, n_steps):
        T = n_steps * self.dt
        t0 = pd.Timestamp(self.start)
        ids = self.faults or [f[0] for f in PLANT_FAULTS]
        table = {f[0]: f for f in PLANT_FAULTS}
        rows = []
        t = rng.exponential(self.fault_interval * 3600) + 1800
        while t < T - 3600:
            fid = int(rng.choice(ids))
            f = table[fid]
            dur = f[5] * 60 * float(np.exp(rng.normal(0, 0.35)))
            end = t + dur
            act = np.nan
            if rng.random() < self.operator_skill:
                act = t + 60 * float(np.exp(rng.normal(np.log(4.0 if f[2] != "ramp" else 15.0), 0.5)))
                if act < end:
                    end = act + 60.0
                else:
                    act = np.nan
            rows.append({"fault_id": fid, "fault": f[1], "start": t, "end": end, "action_time": act})
            t = end + 1800 + rng.exponential(self.fault_interval * 3600)
        modes = []
        if self.mode_interval and self.mode_interval > 0:
            t = rng.exponential(self.mode_interval * 3600)
            cur = "normal"
            while t < T:
                nxt = rng.choice([m for m in ("low", "normal", "high") if m != cur])
                modes.append((t, nxt))
                cur = nxt
                t += rng.exponential(self.mode_interval * 3600) + 3600
        spch = []
        t = rng.exponential(2 * 3600)
        loops = [m[0] for m in _MV if m[1] in ("PH.T", "CO.BT", "K.P")]
        while t < T:
            spch.append((t, str(rng.choice(loops)), float(rng.normal(0, 0.15))))
            t += rng.exponential(2 * 3600)
        # compressor surge episodes: the motor current oscillates around its limit (chattering)
        surges = []
        t = rng.exponential(6 * 3600)
        while t < T:
            d = rng.uniform(10, 30) * 60
            surges.append((t, t + d))
            t += d + rng.exponential(6 * 3600)
        self._surges = surges
        return t0, pd.DataFrame(rows, columns=["fault_id", "fault", "start", "end", "action_time"]), modes, spch

    def _simulate(self, rng, n_steps, faults, modes, spch, record_faults=True, surges=()):
        G, H, a, integ, kint = self._matrices()
        n, p = len(_V), len(_MV)
        noise = np.array([v[6] for v in PLANT_VARIABLES])
        cv = np.array([_I[m[1]] for m in _MV])
        Kc = np.array([m[2] for m in _MV])
        Ki = np.array([m[3] for m in _MV])
        # controller sign: direct effect of the MV on its CV
        sign = np.array([np.sign(H[cv[j], j]) for j in range(p)])
        z = np.zeros(n)
        u = np.zeros(p)
        e_prev = np.zeros(p)
        sp = np.zeros(p)
        Z = np.zeros((n_steps, n), dtype=np.float32)
        mode_arr = np.empty(n_steps, dtype=object)
        lab = np.zeros(n_steps, dtype=np.int16)
        w = np.zeros(n)
        mode_shift = {"low": -0.5, "normal": 0.0, "high": 0.5}
        cur_mode = "normal"
        mode_iter = iter(modes)
        next_mode = next(mode_iter, None)
        sp_iter = iter(spch)
        next_sp = next(sp_iter, None)
        frows = faults.to_dict("records") if record_faults else []
        fstart = np.array([f["start"] for f in frows]) if frows else np.array([])
        table = {f[0]: f for f in PLANT_FAULTS}
        phi = np.where(np.array(_V) == "K.I", 0.0, 0.6)  # colour of the measurement noise
        iki = _I["K.I"]
        surge = np.zeros(n_steps, dtype=bool)
        for a_, b_ in surges:
            surge[int(a_ / self.dt):int(b_ / self.dt)] = True
        nom = np.array([v[3] for v in PLANT_VARIABLES])
        scl = np.array([v[4] for v in PLANT_VARIABLES])
        pct = np.array([v[2] == "%" and v[0] != "R.X" and v[0] != "CO.X" for v in PLANT_VARIABLES])
        zlo = np.where(pct, (0.0 - nom) / scl, -np.inf)
        zhi = np.where(pct, (100.0 - nom) / scl, np.inf)
        for k in range(n_steps):
            t = k * self.dt
            while next_mode is not None and t >= next_mode[0]:
                cur_mode = next_mode[1]
                next_mode = next(mode_iter, None)
            while next_sp is not None and t >= next_sp[0]:
                sp[_MVI[next_sp[1]]] += next_sp[2]
                sp[_MVI[next_sp[1]]] = float(np.clip(sp[_MVI[next_sp[1]]], -0.4, 0.4))
                next_sp = next(sp_iter, None)
            sp[0] = mode_shift[cur_mode]
            # active fault
            fid, fk = 0, None
            if frows:
                j = int(np.searchsorted(fstart, t, side="right")) - 1
                if j >= 0 and t < frows[j]["end"]:
                    fid = frows[j]["fault_id"]
                    fk = (table[fid], t - frows[j]["start"])
            lab[k] = fid
            mode_arr[k] = cur_mode
            d = np.zeros(n)
            meas_bias = np.zeros(n)
            stuck = None
            if fk is not None:
                f, tau_f = fk
                kind, target, mag = f[2], f[3], f[4]
                if kind == "stuck":
                    stuck = (_MVI[target], mag)
                elif kind == "ramp":
                    d[_I[target]] = mag * tau_f / 60.0 / 4.0
                elif kind == "step":
                    d[_I[target]] = mag
                elif kind == "bias":
                    meas_bias[_I[target]] = mag
            y = z + meas_bias
            e = sp - y[cv]
            du = sign * (Kc * (e - e_prev) + Ki * e)
            u = np.clip(u + du, -3.5, 3.5)
            e_prev = e
            if stuck is not None:
                u[stuck[0]] = stuck[1]
            drive = G @ z + H @ u + d
            z_new = np.where(integ, z + kint * (drive - 0.0), a * z + (1 - a) * drive)
            w = phi * w + rng.normal(0, 1, n) * noise
            if surge[k]:  # oscillation with a period of two samples around the limit
                w[iki] += 1.5 if k % 2 == 0 else -0.5
            z = np.clip(z_new, zlo, zhi)
            Z[k] = z + w + meas_bias
        return Z, mode_arr, lab

    def run(self) -> SimulationResult:
        """Simulate and return process data, alarm log, faults and configuration."""
        rng = np.random.default_rng(self.random_state)
        n_steps = int(self.days * 86400 / self.dt)
        t0, faults, modes, spch = self._schedule(rng, n_steps)
        # alarm limits from one fault-free day in the normal mode (the practice of the thesis)
        ref_rng = np.random.default_rng(None if self.random_state is None else self.random_state + 10_000)
        n_ref = int(86400 / self.dt)
        Zr, _, _ = self._simulate(ref_rng, n_ref, faults.iloc[0:0], [], [], record_faults=False)
        Z, mode_arr, lab = self._simulate(rng, n_steps, faults, modes, spch, surges=self._surges)
        idx = pd.date_range(t0, periods=n_steps, freq=pd.Timedelta(seconds=self.dt))
        nom = np.array([v[3] for v in PLANT_VARIABLES])
        sc = np.array([v[4] for v in PLANT_VARIABLES])
        X = pd.DataFrame(nom + sc * Z, index=idx, columns=_V)
        Xr = pd.DataFrame(nom + sc * Zr, columns=_V)
        mad = self._configure(Xr, X)
        log = mad.apply(X)
        if self.state_based:
            from ..design import ModeBasedLimits

            tags = ["FT.F", "MX.F"]
            ok = lab == 0
            mb = ModeBasedLimits(quantile=0.9995, margin=self.margin).fit(X.loc[ok, tags], mode_arr[ok])
            sb = mb.apply(X[tags], mode_arr).to_frame()
            m = mad.to_frame().set_index("alarm")
            sb["priority"] = [m.at[a, "priority"] if a in m.index else 3 for a in sb["alarm"]]
            log = log.filter(mask=~log.to_frame()["tag"].isin(tags).to_numpy()).concat(AlarmLog(sb))
        log = self._decorate(log, faults, t0, rng, mad)
        faults_abs = faults.copy()
        for c in ("start", "end", "action_time"):
            faults_abs[c] = t0 + pd.to_timedelta(faults_abs[c], unit="s")
        return SimulationResult(X=X, log=log, faults=faults_abs, mad=mad, hierarchy=self.hierarchy(),
                                modes=pd.Series(mode_arr, index=idx, name="mode"),
                                labels=pd.Series(lab, index=idx, name="fault_id"),
                                info={"dt": self.dt, "days": self.days, "random_state": self.random_state},
                                surges=pd.DataFrame([(t0 + pd.Timedelta(seconds=a), t0 + pd.Timedelta(seconds=b))
                                                     for a, b in self._surges], columns=["start", "end"]))

    def _configure(self, Xr: pd.DataFrame, X: pd.DataFrame) -> MasterAlarmDatabase:
        rows = []
        desc = {v[0]: v for v in PLANT_VARIABLES}
        for c in _V:
            x = Xr[c].to_numpy()
            lo, hi = np.quantile(x, [0.0005, 0.9995])
            rng_ = hi - lo
            m = self.margin * rng_
            db = 0.05 * rng_
            crit = c in _CRITICAL
            cons, act = _CONSEQ.get(c, ("Off-spec operation", f"Check {desc[c][1].lower()}"))
            for cond, lim in (("HI", hi + m), ("LO", lo - m)):
                rows.append({"tag": c, "condition": cond, "limit": lim, "deadband": db, "on_delay": 2,
                             "off_delay": 2, "priority": 2 if crit else 3, "consequence": cons,
                             "corrective_action": act, "response_time": 300 if crit else 900,
                             "severity": "major" if crit else "minor", "unit": desc[c][2],
                             "description": desc[c][1]})
            if crit:
                for cond, lim in (("HH", hi + 2.0 * rng_), ("LL", lo - 2.0 * rng_)):
                    rows.append({"tag": c, "condition": cond, "limit": lim, "deadband": db, "on_delay": 2,
                                 "off_delay": 2, "priority": 1, "consequence": cons, "corrective_action": act,
                                 "response_time": 120, "severity": "severe", "unit": desc[c][2],
                                 "description": desc[c][1]})
        df = pd.DataFrame(rows)
        if self.nuisance:
            # chattering: motor current HI limit without deadband and delay (surges make it chatter)
            xr = Xr["K.I"].to_numpy()
            m = (df["tag"] == "K.I") & (df["condition"] == "HI")
            df.loc[m, ["limit", "deadband", "on_delay", "off_delay"]] = [np.quantile(xr, 0.999), 0.0, 1, 1]
            # standing alarm: decanter temperature HI below the high-throughput operating point
            m = (df["tag"] == "DC.T") & (df["condition"] == "HI")
            df.loc[m, ["limit", "deadband"]] = [np.quantile(Xr["DC.T"], 0.75), 1.0]
            # redundant pair: separator temperature HI duplicates cooler outlet HI
            m = (df["tag"] == "SP.T") & (df["condition"] == "HI")
            df.loc[m, "limit"] = df.loc[(df["tag"] == "CL.T") & (df["condition"] == "HI"), "limit"].to_numpy()[0] - 0.5
        return MasterAlarmDatabase(df)

    def _decorate(self, log: AlarmLog, faults: pd.DataFrame, t0, rng, mad) -> AlarmLog:
        df = log.to_frame()
        hier = self.hierarchy()
        df["area"] = [hier.of(t, "area") for t in df["tag"]]
        df["punit"] = [hier.of(t, "punit") for t in df["tag"]]
        df["console"] = df["area"].map(_CONSOLE)
        # ground truth: fault active at activation (or ended less than 10 min before)
        sec = (df["start"] - t0).dt.total_seconds().to_numpy()
        fid = np.zeros(len(df), dtype=int)
        for _, f in faults.iterrows():
            m = (sec >= f["start"]) & (sec <= f["end"] + 600)
            fid[m & (fid == 0)] = f["fault_id"]
        names = {f[0]: f[1] for f in PLANT_FAULTS} | {0: "Normal operation"}
        df["fault_id"] = fid
        df["fault"] = [names[i] for i in fid]
        # acknowledgements of the annunciated alarms (priorities 1-2 always, 3 mostly)
        prio = pd.to_numeric(df["priority"], errors="coerce").fillna(3).to_numpy()
        delay = np.exp(rng.normal(np.log(np.where(prio <= 1, 25, np.where(prio <= 2, 45, 90))), 0.6))
        acked = rng.random(len(df)) < np.where(prio <= 2, 0.98, 0.8)
        df["ack"] = df["start"] + pd.to_timedelta(np.where(acked, delay, np.nan), unit="s")
        # shelving of the chattering alarm: after 3 activations within 5 minutes, shelve for 30 minutes
        df["shelved"] = False
        rows_extra = []
        ki = df.index[df["alarm"] == "K.I.HI"].to_numpy()
        shelf_until = pd.Timestamp.min
        times = df.loc[ki, "start"].to_numpy()
        for pos, i in enumerate(ki):
            t = df.at[i, "start"]
            if t < shelf_until:
                df.at[i, "shelved"] = True
                continue
            if pos >= 2 and (times[pos] - times[pos - 2]) <= np.timedelta64(300, "s") and rng.random() < 0.5:
                shelf_until = t + pd.Timedelta(minutes=30)
                rows_extra.append({"alarm": "K.I.HI", "tag": "K.I", "condition": "SHELVE", "start": t,
                                   "end": shelf_until, "priority": "", "kind": "event", "area": "A200",
                                   "punit": "Compressor", "console": "C2", "fault_id": df.at[i, "fault_id"],
                                   "fault": df.at[i, "fault"], "ack": pd.NaT, "shelved": False})
        # corrective operator actions
        table = {f[0]: f for f in PLANT_FAULTS}
        for _, f in faults.iterrows():
            if np.isnan(f["action_time"]):
                continue
            fdef = table[f["fault_id"]]
            tag = fdef[6]
            area = hier.of(fdef[3], "area") if fdef[3] in _I else _area_of_mv(fdef[3])
            rows_extra.append({"alarm": tag, "tag": tag, "condition": "", "start": t0 + pd.Timedelta(seconds=f["action_time"]),
                               "end": pd.NaT, "priority": "", "kind": "action", "area": area, "punit": "",
                               "console": _CONSOLE.get(area, "C1"), "fault_id": f["fault_id"], "fault": f["fault"],
                               "ack": pd.NaT, "shelved": False})
        if rows_extra:
            df = pd.concat([df, pd.DataFrame(rows_extra)], ignore_index=True)
        return AlarmLog(df)


def _area_of_mv(mv: str) -> str:
    for m in _MV:
        if m[0] == mv:
            return PLANT_VARIABLES[_I[m[1]]][8]
    return "A100"
