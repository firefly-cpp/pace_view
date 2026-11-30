"""Unit tests for heart-rate zones and training impulse (TRIMP)."""
import math

import numpy as np
import pandas as pd
import pytest

from pace_view.data_cleaning import AthleteConfig, DataCleaner

CFG = AthleteConfig(h_r_max=190, h_r_rest=55)


def samples(hr, seconds=1.0):
    hr = np.asarray(hr, dtype=float)
    return pd.DataFrame({"h_r": hr, "dt_s": np.full(len(hr), seconds)})


def goldencheetah_trimp_points(minutes, avg_hr, rest, maximum, k=1.92):
    """TRIMP Points as implemented in GoldenCheetah (src/Metrics/TRIMPPoints.cpp)."""
    x = (avg_hr - rest) / (maximum - rest)
    return minutes * x * 0.64 * math.exp(k * x)


def test_banister_trimp_equals_goldencheetah_for_constant_heart_rate():
    df = samples(np.full(3600, 150.0))
    expected = goldencheetah_trimp_points(60.0, 150.0, CFG.h_r_rest, CFG.h_r_max)
    assert DataCleaner().bannister_trimp(df, CFG) == pytest.approx(expected, rel=1e-9)


def test_banister_trimp_does_not_credit_pauses():
    ride = samples(np.full(600, 140.0))
    paused = ride.copy()
    paused.loc[300, "dt_s"] = 1800.0  # 30-min pause before this sample
    trimp = DataCleaner().bannister_trimp
    assert trimp(paused, CFG) == pytest.approx(trimp(ride, CFG) * (599 + CFG.max_gap_s) / 600)


def test_edwards_trimp_weights_zones_one_to_five():
    hrr = [0.55, 0.65, 0.75, 0.85, 0.95]  # one value inside each zone
    hr = np.repeat([CFG.h_r_rest + x * (CFG.h_r_max - CFG.h_r_rest) for x in hrr], 600)  # 10 min each
    assert DataCleaner().edwards_trimp(samples(hr), CFG) == pytest.approx(10 * (1 + 2 + 3 + 4 + 5))


def test_samples_without_heart_rate_are_not_assigned_to_a_zone():
    df = samples([np.nan, np.nan, 100.0, 180.0])
    zones = DataCleaner().assign_zones_hrr(df["h_r"], CFG)
    assert zones.tolist() == [0, 0, 1, 5]
    assert sum(DataCleaner().time_in_zones(df, CFG).values()) == 2.0
