"""
Counterfactual analysis for estimating environmental impact on performance.
"""

import numpy as np
from sklearn.base import clone

class CounterfactualAnalyzer:
    """
    Counterfactual analysis using the trained Digital Twin.
    Compares predicted HR under actual vs. standard conditions.
    """

    def __init__(self, model, standard_env=None, min_weather_rides=20, folds=5):
        self.model = model
        self.standard_env = standard_env or {"temp": 20.0, "hum": 40.0, "ele": 100.0}
        self.min_weather_rides = min_weather_rides
        self.folds = folds
        self.weather_effect = None  # set by fit_weather_effect()

    def fit_weather_effect(self, df_history):
        """
        Ride-level effect of temperature and humidity on heart rate. Held-out residuals of an HR model
        without temperature/humidity (cross-fitting over rides) are averaged per ride and regressed on the
        ride's mean temperature and humidity relative to the reference values (least squares).
        """
        self.weather_effect = None
        cols = [f for f in self.model.features if f not in ("temp", "hum")]
        df = df_history.dropna(subset=cols + ["hr", "temp", "hum"])
        if "weather_imputed" in df.columns:
            df = df[~df["weather_imputed"].astype(bool)]
        rides = df["ride_id"].unique()
        if len(rides) < max(self.min_weather_rides, 2 * self.folds):
            return None
        rows = []
        for k in range(self.folds):
            held_out = rides[k::self.folds]
            train = df[~df["ride_id"].isin(held_out)].iloc[::30]
            model = clone(self.model.model).fit(train[cols], train["hr"])
            for ride_id in held_out:
                ride = df[df["ride_id"] == ride_id].iloc[::10]
                rows.append([np.mean(ride["hr"] - model.predict(ride[cols])), ride["temp"].mean(), ride["hum"].mean()])
        r = np.array(rows)
        X = np.column_stack([np.ones(len(r)), r[:, 1] - self.standard_env["temp"], r[:, 2] - self.standard_env["hum"]])
        coef, *_ = np.linalg.lstsq(X, r[:, 0], rcond=None)
        resid = r[:, 0] - X @ coef
        cov = resid @ resid / (len(r) - 3) * np.linalg.pinv(X.T @ X)
        self.weather_effect = {"coef": coef, "cov": cov, "n_rides": len(r)}
        return self.weather_effect

    def analyze(self, df_new):
        """
        Add counterfactual fields (env_penalty_bpm, drift, hr_predicted) to a ride.
        """
        if not self.model.is_trained:
            raise Exception("Model not trained.")

        df_new = df_new.copy()

        # 1. Predict HR under actual conditions
        X_actual = df_new[self.model.features].fillna(0)
        hr_actual_pred = self.model.model.predict(X_actual)

        # 2. Predict HR under standard conditions -> counterfactual
        X_standard = X_actual.copy()
        for key, value in self.standard_env.items():
            if key in X_standard.columns:
                X_standard[key] = value

        hr_standard_pred = self.model.model.predict(X_standard)

        # 3. Calculate deltas
        df_new["hr_predicted"] = hr_actual_pred

        df_new["env_penalty_bpm"] = hr_actual_pred - hr_standard_pred
        # temperature/humidity part: ride-level linear effect with 95% confidence interval (fit_weather_effect)
        weather_missing = "weather_imputed" in df_new.columns and df_new["weather_imputed"].all()
        if self.weather_effect is not None and not weather_missing:
            coef, cov = self.weather_effect["coef"], self.weather_effect["cov"]
            dT, dH = df_new["temp"] - self.standard_env["temp"], df_new["hum"] - self.standard_env["hum"]
            df_new["env_penalty_thermal_bpm"] = coef[1] * dT + coef[2] * dH
            x = np.array([0.0, dT.mean(), dH.mean()])
            df_new.attrs["atm_ci95_bpm"] = float(1.96 * np.sqrt(x @ cov @ x))
        else:
            df_new["env_penalty_thermal_bpm"] = float("nan")
            df_new.attrs["atm_reason"] = "No observed weather data." if weather_missing or self.model.n_weather_rides == 0 else (
                f"Only {self.model.n_weather_rides} training rides with observed weather (minimum {self.min_weather_rides})."
            )

        df_new["drift"] = df_new["hr"] - df_new["hr_predicted"]

        return df_new
