"""On- and off-delay together must act as the timer logic of the control system."""

import numpy as np
import pandas as pd
import pytest

from alarmkit import AlarmLog
from alarmkit.preprocessing import DelayTimerFilter
from alarmkit.rationalization import delay_what_if

T = pd.Timestamp("2026-01-01")


def to_log(intervals):
    s = [T + pd.Timedelta(seconds=int(a)) for a, _ in intervals]
    e = [pd.NaT if b is None else T + pd.Timedelta(seconds=int(b)) for _, b in intervals]
    return AlarmLog(pd.DataFrame({"alarm": "A", "start": s, "end": pd.to_datetime(e)}))


def state_machine(intervals, on, off):
    """Raise times of an alarm with timers, simulated second by second."""
    horizon = max(b for _, b in intervals) + on + off + 2
    raw = np.zeros(horizon, dtype=bool)
    for a, b in intervals:
        raw[a:b] = True
    raised, up, down, out = False, 0, 0, []
    for k in range(horizon):
        up, down = (up + 1, 0) if raw[k] else (0, down + 1)
        if not raised and up >= on:
            raised = True
            out.append(k + 1)
        elif raised and down > off:
            raised = False
    return out


def test_fleeting_pulses_never_raise_the_alarm():
    log = to_log([(10 * k, 10 * k + 5) for k in range(10)])
    assert len(DelayTimerFilter(on_delay=20, off_delay=30).fit_transform(log)) == 0
    assert delay_what_if(log, on_delays=(20,), off_delays=(30,))["remaining"].tolist() == [0]


@pytest.mark.parametrize("on, off", [(5, 10), (20, 30), (10, 3), (1, 60)])
def test_equals_the_state_machine(on, off):
    rng = np.random.default_rng(on * 100 + off)
    for _ in range(40):
        cuts = np.cumsum(rng.integers(1, 30, 40))
        iv = [(int(a), int(b)) for a, b in zip(cuts[::2], cuts[1::2])]
        got = DelayTimerFilter(on_delay=on, off_delay=off).fit_transform(to_log(iv)).to_frame()
        sec = ((got["start"] - T).dt.total_seconds()).astype(int).tolist() if len(got) else []
        assert sec == state_machine(iv, on, off)


def test_open_and_overlapping_annunciations():
    f = DelayTimerFilter(on_delay=10, off_delay=10)
    out = f.fit_transform(to_log([(0, 5), (100, None)])).to_frame()   # still standing: kept
    assert len(out) == 1 and pd.isna(out["end"].iloc[0])
    out = f.fit_transform(to_log([(0, 60), (20, 30)])).to_frame()     # a nested record does not shorten it
    assert len(out) == 1 and out["end"].iloc[0] == T + pd.Timedelta(seconds=60)


def test_other_alarms_and_events_are_untouched():
    df = pd.DataFrame({"alarm": ["A", "B"], "start": [T, T], "end": [T + pd.Timedelta(seconds=5)] * 2})
    out = DelayTimerFilter(on_delay=20, off_delay=30, alarms=["A"]).fit_transform(AlarmLog(df)).to_frame()
    assert out["alarm"].tolist() == ["B"]
