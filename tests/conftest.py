import numpy as np
import pandas as pd
import pytest

from alarmkit import AlarmLog
from alarmkit.datasets import load_plant, make_alarm_sequences


@pytest.fixture(scope="session")
def plant():
    """Three simulated days of the benchmark plant (cached)."""
    return load_plant(days=3, random_state=1)


@pytest.fixture(scope="session")
def sequences():
    return make_alarm_sequences(n_per_class=30, n_classes=4, random_state=0)


@pytest.fixture
def toy_log():
    df = pd.DataFrame({
        "tag": ["T1", "P2", "T1", "P2", "T1", "V9", "T1"],
        "condition": ["HI", "LO", "HI", "LO", "HI", "", "HI"],
        "start": [0, 5, 100, 104, 200, 210, 203],
        "end": [3, 9, 103, 110, 201, np.nan, 205],
        "kind": ["alarm", "alarm", "alarm", "alarm", "alarm", "action", "alarm"],
    })
    return AlarmLog(df)
