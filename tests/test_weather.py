"""Unit tests for weather retrieval, caching, and imputation (no real API calls)."""
import shutil
from types import SimpleNamespace

import numpy as np
import pandas as pd

from pace_view import data_parsing
from pace_view.data_parsing import DataParser

TCX = "tests/data/1.tcx"


class FakeWeatherIdentification:
    calls = []

    def __init__(self, positions, timestamps, api_key):
        FakeWeatherIdentification.calls.append({"positions": np.asarray(positions), "timestamps": timestamps})

    def get_weather(self, time_delta):
        FakeWeatherIdentification.calls[-1]["time_delta"] = time_delta
        return []

    def get_average_weather_data(self, timestamps, weather_list):
        return [SimpleNamespace(temperature=24.0, relative_humidity=65.0, wind_speed=18.0, wind_direction=200.0)
                for _ in timestamps]


def test_without_api_key_weather_is_flagged_as_imputed():
    act, weather = DataParser(weather_api_key=None).parse_file(TCX)
    assert len(weather) == len(act["timestamps"])
    assert all(w["imputed"] for w in weather)


def test_api_request_is_minimised_and_cached(tmp_path, monkeypatch):
    FakeWeatherIdentification.calls = []
    monkeypatch.setattr(data_parsing, "WeatherIdentification", FakeWeatherIdentification)
    ride = tmp_path / "1.tcx"
    shutil.copy(TCX, ride)
    parser = DataParser(weather_api_key="dummy-key")
    _, first = parser.parse_file(str(ride))
    _, second = parser.parse_file(str(ride))
    assert len(FakeWeatherIdentification.calls) == 1  # second parse reads the cache
    call = FakeWeatherIdentification.calls[0]
    assert np.allclose(call["positions"], np.round(call["positions"], 2))  # about 1 km
    assert call["time_delta"] == 60  # one request per hour of riding
    assert (tmp_path / "1.tcx.weather.csv").exists()
    assert first[0]["hum"] == second[0]["hum"] == 65.0  # relative humidity is read
    assert not any(w.get("imputed", False) for w in second)


def test_user_supplied_weather_file_is_used(tmp_path, monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("the API must not be called when a weather file exists")

    monkeypatch.setattr(data_parsing, "WeatherIdentification", fail)
    ride = tmp_path / "1.tcx"
    shutil.copy(TCX, ride)
    n = len(DataParser().parse_file(TCX)[0]["timestamps"])
    pd.DataFrame({"temp": np.full(n, 28.0), "hum": 70.0, "wspd": 10.0, "wdir": 90.0}).to_csv(
        tmp_path / "1.tcx.weather.csv", index=False)
    _, weather = DataParser(weather_api_key="dummy-key").parse_file(str(ride))
    assert weather[0]["temp"] == 28.0 and weather[0]["hum"] == 70.0
