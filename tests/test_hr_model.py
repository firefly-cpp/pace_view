"""Unit tests for the HR model, the scenario comparison, and the rationale generator."""
import numpy as np
import pandas as pd
import pytest

from pace_view.counterfactual import CounterfactualAnalyzer
from pace_view.digital_twin import DEFAULT_FEATURES, DigitalTwinModel
from pace_view.rationale import RationaleGenerator


def synthetic_history(n_rides=4, n=900, observed_weather=True, beta=0.0, seed=0):
    """Rides whose heart rate follows the 120-s trailing mean of virtual power plus beta bpm per degree C."""
    rng = np.random.default_rng(seed)
    rides = []
    for r in range(n_rides):
        power = np.where((np.arange(n) // 120) % 2 == 0, 120.0, 220.0) + 20 * r
        df = pd.DataFrame({
            "time": pd.Timestamp("2025-06-01", tz="UTC") + pd.Timedelta(days=r) + pd.to_timedelta(np.arange(n), unit="s"),
            "virtual_power": power,
            "speed_mps": power / 25.0,
            "ele": np.full(n, 300.0),
            "grad": np.zeros(n),
            "headwind_mps": np.zeros(n),
            "dist": np.cumsum(power / 25.0),
            "temp": np.full(n, 8.0 + (7 * r) % 24),
            "hum": np.full(n, 50.0),
            "weather_imputed": not observed_weather,
            "ride_id": f"ride{r}",
        })
        df = DigitalTwinModel.add_lag_features(df)
        df["hr"] = 60 + 0.4 * df["pv_120s"] + beta * (df["temp"] - 20.0) + rng.normal(0, 2) + rng.normal(0, 1, n)
        rides.append(df)
    return pd.concat(rides, ignore_index=True)


def test_default_features_are_lag_aware():
    assert DEFAULT_FEATURES[:5] == ["pv_30s", "pv_120s", "speed_30s", "speed_120s", "elapsed_s"]
    assert DigitalTwinModel().features == DEFAULT_FEATURES


def test_lag_features_are_trailing_time_means():
    df = pd.DataFrame({
        "time": pd.Timestamp("2025-06-01") + pd.to_timedelta(np.arange(200), unit="s"),
        "virtual_power": np.r_[np.zeros(60), np.full(140, 100.0)],
        "speed_mps": np.full(200, 8.0),
    })
    df = DigitalTwinModel.add_lag_features(df)
    assert df.loc[74, "pv_30s"] == pytest.approx(50.0)  # 15 of the last 30 s at 100 W
    assert df.loc[89, "pv_30s"] == pytest.approx(100.0)
    assert df.loc[179, "pv_120s"] == pytest.approx(100.0)
    assert df.loc[199, "elapsed_s"] == 199.0
    assert df["speed_120s"].to_numpy() == pytest.approx(8.0)


def test_imputed_weather_is_not_used_for_training():
    hist = synthetic_history(observed_weather=False)
    model = DigitalTwinModel()
    model.train(hist)
    assert "temp" not in model.features and "hum" not in model.features
    assert model.n_train_rides == 4 and model.n_weather_rides == 0


def test_evaluate_reports_held_out_error_and_baseline():
    hist = synthetic_history()
    model = DigitalTwinModel()
    model.train(hist)
    result = model.evaluate(hist)
    assert result["n_rides"] == 4
    assert result["mae"] < result["baseline_mae"]


def test_atmosphere_not_assessed_with_short_weather_history():
    hist = synthetic_history()
    model = DigitalTwinModel()
    model.train(hist)
    ride = hist[hist.ride_id == "ride0"].copy()
    out = CounterfactualAnalyzer(model, min_weather_rides=40).analyze(ride)
    assert out["env_penalty_thermal_bpm"].isna().all()
    report = RationaleGenerator().build_report(out)
    assert report["Rationales"]["Atmosphere"].startswith("NOT ASSESSED: Only 4 training rides")


def test_weather_effect_is_recovered_with_enough_history():
    hist = synthetic_history(n_rides=24, n=600, beta=1.0)
    model = DigitalTwinModel()
    model.train(hist)
    analyzer = CounterfactualAnalyzer(model, min_weather_rides=20)
    effect = analyzer.fit_weather_effect(hist)
    assert effect["n_rides"] == 24
    assert effect["coef"][1] == pytest.approx(1.0, abs=0.25)  # bpm per degree C
    hot = analyzer.analyze(hist[hist.temp == hist.temp.max()].copy())
    assert hot["env_penalty_thermal_bpm"].mean() > 3
    assert RationaleGenerator().build_report(hot)["Rationales"]["Atmosphere"].startswith("HEAT STRESS (MODEL ESTIMATE)")


def test_no_weather_effect_is_not_flagged():
    hist = synthetic_history(n_rides=24, n=600, beta=0.0)
    model = DigitalTwinModel()
    model.train(hist)
    analyzer = CounterfactualAnalyzer(model, min_weather_rides=20)
    analyzer.fit_weather_effect(hist)
    for temp in (hist.temp.min(), hist.temp.max()):
        out = analyzer.analyze(hist[hist.temp == temp].copy())
        assert RationaleGenerator().build_report(out)["Rationales"]["Atmosphere"].startswith("NEUTRAL")


def test_rationales_are_labelled_as_model_estimates():
    df = pd.DataFrame({"headwind_mps": np.zeros(600), "grad": np.zeros(600), "env_penalty_thermal_bpm": np.full(600, 5.0),
                       "speed_mps": np.full(600, 8.0), "virtual_power": np.full(600, 150.0), "hr": np.full(600, 130.0),
                       "temp": np.full(600, 30.0)})
    report = RationaleGenerator().build_report(df)
    assert report["Rationales"]["Atmosphere"].startswith("HEAT STRESS (MODEL ESTIMATE):")
    assert "not a physiological diagnosis" in report["Rationales"]["Atmosphere"]
    assert "exploratory" in report["Note"].lower()
