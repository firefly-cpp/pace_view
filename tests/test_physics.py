"""Unit tests for the physics engine (virtual power)."""
import numpy as np
import pandas as pd
import pytest

from pace_view.physics import PhysicsEngine

M_PER_DEG_LAT = 111_195.0


def straight_ride(n=40, speed=10.0, ele_step=0.0, wind=0.0, wind_dir=0.0):
    """Ride due north at constant speed, one sample per second."""
    return pd.DataFrame({
        "lat": 47.0 + np.arange(n) * speed / M_PER_DEG_LAT,
        "lon": np.full(n, 15.0),
        "ele": 300.0 + np.arange(n) * ele_step,
        "dist": np.arange(n) * speed,
        "speed_mps": np.full(n, speed),
        "wind_speed_mps": np.full(n, wind),
        "wind_dir": np.full(n, wind_dir),
    })


def test_flat_calm_ride_matches_closed_form():
    eng = PhysicsEngine()
    df = eng.calculate_virtual_power(straight_ride())
    v = 10.0
    wheel = 0.5 * eng.rho * eng.cd_a * v**3 + eng.mass * eng.g * eng.crr * v
    assert df["grad"].abs().max() == pytest.approx(0.0)
    assert df["virtual_power"].to_numpy() == pytest.approx(wheel / eng.eta, rel=1e-9)


def test_headwind_and_tailwind_components():
    north = PhysicsEngine().calculate_virtual_power(straight_ride(wind=5.0, wind_dir=0.0))
    south = PhysicsEngine().calculate_virtual_power(straight_ride(wind=5.0, wind_dir=180.0))
    assert north["headwind_mps"].to_numpy() == pytest.approx(5.0, abs=1e-6)
    assert south["headwind_mps"].to_numpy() == pytest.approx(-5.0, abs=1e-6)
    assert north["virtual_power"].mean() > south["virtual_power"].mean()


def test_climb_adds_gravitational_power():
    eng = PhysicsEngine()
    df = eng.calculate_virtual_power(straight_ride(ele_step=0.5))  # 0.5 m per 10 m = 5 %
    steady = df.iloc[10:]  # after the 10-sample elevation smoothing window
    assert steady["grad"].to_numpy() == pytest.approx(0.05)
    expected = eng.mass * eng.g * np.sin(np.arctan(0.05)) * 10.0
    assert steady["p_grav"].to_numpy() == pytest.approx(expected)


def test_gradient_is_clipped_and_power_is_non_negative():
    up = PhysicsEngine().calculate_virtual_power(straight_ride(ele_step=5.0))  # 50 %
    down = PhysicsEngine().calculate_virtual_power(straight_ride(ele_step=-1.0))  # -10 %
    assert up["grad"].max() == pytest.approx(0.25)
    assert (down["virtual_power"] >= 0).all()
    assert down["virtual_power"].iloc[10:].max() == 0.0


def test_constants_are_configurable():
    light = PhysicsEngine(rider_mass=60, bike_mass=8, cd_a=0.25, crr=0.004, rho=1.1, drivetrain_efficiency=1.0)
    assert (light.mass, light.cd_a, light.crr, light.rho, light.eta) == (68, 0.25, 0.004, 1.1, 1.0)
    ride = straight_ride(ele_step=0.5)
    heavy = PhysicsEngine(rider_mass=90).calculate_virtual_power(ride.copy())["virtual_power"].mean()
    assert light.calculate_virtual_power(ride.copy())["virtual_power"].mean() < heavy
