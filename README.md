<h1 align="center">
🚴‍♂️ PACE-VIEW: Explainable Cycling Intelligence Dashboard
</h1>

<p align="center">
  <img alt="PyPI Version" src="https://img.shields.io/pypi/v/pace-view.svg" href="https://pypi.python.org/pypi/pace-view">
  <img alt="PyPI - Python Version" src="https://img.shields.io/pypi/pyversions/pace-view.svg">
  <img alt="PyPI - Downloads" src="https://img.shields.io/pypi/dm/pace-view.svg">
  <img alt="Packaging status" src="https://repology.org/badge/tiny-repos/python:pace-view.svg" href="https://repology.org/project/python:pace-view/versions">
  <a href="https://github.com/firefly-cpp/pace_view/blob/main/LICENSE"><img alt="GitHub license" src="https://img.shields.io/github/license/firefly-cpp/pace_view.svg"></a>
  <img alt="Documentation Status" src="https://readthedocs.org/projects/pace-view/badge/?version=latest" href="https://pace-view.readthedocs.io/en/latest/?badge=latest">
</p>

<p align="center">
   <!-- ALL-CONTRIBUTORS-BADGE:START - Do not remove or modify this section -->
  <a href="#-contributors"><img alt="All Contributors" src="https://img.shields.io/badge/all_contributors-3-orange.svg"></a>
  <!-- ALL-CONTRIBUTORS-BADGE:END -->
  <img alt="GitHub repo size" src="https://img.shields.io/github/repo-size/firefly-cpp/pace_view">
  <img alt="GitHub commit activity" src="https://img.shields.io/github/commit-activity/w/firefly-cpp/pace_view.svg">
  <a href="https://github.com/firefly-cpp/pace_view/issues"><img alt="Open issues" src="https://img.shields.io/github/issues/firefly-cpp/pace_view"></a>
  <a href="https://github.com/firefly-cpp/pace_view/issues?q=is%3Aissue+is%3Aclosed"><img alt="Closed issues" src="https://img.shields.io/github/issues-closed/firefly-cpp/pace_view"></a>
</p>

PACE-VIEW turns raw TCX rides into decision-ready insights for athletes and coaches.  
It combines a physics model of cycling, a Random Forest model of the athlete's heart-rate response, and an explanation layer in one interactive dashboard. All environmental explanations are exploratory, model-based estimates, not physiological conclusions.

### 💪 Why PACE-VIEW?
- **Dashboard-first workflow**: inspect workload, HR zone mix, efficiency trends, and per-session explanations in one place.
- **Explainability by design**: use scenario comparison, rule-based rationales, and pattern mining to explore which conditions may have made a session harder or easier.
- **Physics + ML pipeline**: quantify wind/terrain/environmental load and compare expected vs observed physiology.
- **Modular architecture**: run the full web app or use components independently in scripts.

## 📦 Installation 
### Install PACE-VIEW with pip
Core library (pipeline, models, explanations):

```
pip install pace_view
```

With the interactive dashboard and examples (Dash/Flask):

```
pip install "pace_view[dashboard]"
```

### Install directly from the source code:

```
git clone https://github.com/firefly-cpp/pace_view.git
cd pace_view
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -e ".[dashboard,test]"
```

Alternatively with Poetry:

```
poetry install --all-extras
```

### ↗️ Quick start
Run the full dashboard:

```
python examples/full_dashboard.py
```

Then open an activity to view detailed explanations and decision-support outputs.

- **Free software**: MIT license
- **Python versions**: 3.11, 3.12, 3.13 (tested with GitHub Actions on Ubuntu, Windows, and macOS)
- **Documentation**: [https://pace-view.readthedocs.io/en/latest/](https://pace-view.readthedocs.io/en/latest/)
- **Tested** OS: Windows, Ubuntu, Fedora, Alpine, Arch, macOS. **However, that does not mean it does not work on others**

## ✨ Implemented Components
![PACE-VIEW architecture](.github/img/architecture.png)

### Component 1: Data Ingestion & Preprocessing
This component loads raw activity and weather signals, aligns timestamps, and builds clean dataframes for downstream modeling.  
Classes/modules: `DataParser` ([pace_view/data_parsing.py](pace_view/data_parsing.py)), `DataCleaner` ([pace_view/data_cleaning.py](pace_view/data_cleaning.py)).

### Component 2: Environmental Quantification
This component quantifies external/mechanical load and learns expected physiological behavior from historical rides.  
Classes/modules: `PhysicsEngine` ([pace_view/physics.py](pace_view/physics.py)), `DigitalTwinModel` ([pace_view/digital_twin.py](pace_view/digital_twin.py)).

### Component 3: Explanation Layer
This component compares predictions under actual and reference conditions (scenario comparison), generates rule-based rationales, and mines global patterns.
Classes/modules: `CounterfactualAnalyzer` ([pace_view/counterfactual.py](pace_view/counterfactual.py)), `RationaleGenerator` ([pace_view/rationale.py](pace_view/rationale.py)), `PatternMiner` ([pace_view/mining.py](pace_view/mining.py)).

### Component 4: Interactive Dashboard & Decision Support
This component exposes session-level explanation and inter-session analysis through the web UI and example views.  
Classes/modules: `ContextTrainer` ([pace_view/core.py](pace_view/core.py)) plus the Flask/Dash app in [examples/full_dashboard.py](examples/full_dashboard.py).

## 📓 Examples

Run these from the repository root:

1. `python examples/full_dashboard.py`  
   Runs the full interactive dashboard with all cards and activity detail routing. It is the end-to-end example that combines visualization and contextual explanations.

2. `python examples/activity_detail_page_example.py`  
   Serves only the activity detail page for a single example TCX activity. It demonstrates the detail view with ContextTrainer output but without the full dashboard.

3. `python examples/context_trainer_text_example.py`  
   Runs ContextTrainer without Flask or Dash and prints text-only results to the terminal. It demonstrates model fitting, pattern mining, and single-activity explanation in CLI form.

4. `python examples/hr_zone_mix_example.py`  
   Shows only the HR Zone Mix card with period controls. It demonstrates the zone-distribution visualization in isolation.

5. `python examples/efficiency_over_time_example.py`  
   Shows only the Efficiency Over Time card with rolling-window controls. It demonstrates how trend window changes affect the efficiency plot.

6. `python examples/hr_vs_speed_duration_example.py`  
   Shows only the HR vs Speed x Duration heatmap card. It demonstrates the binned relationship between duration, speed, and heart rate.

## Repository Structure

- `pace_view/` core pipeline modules
- `examples/` runnable examples (dashboard, single cards, CLI)
- `examples/data/` sample TCX files used by the examples
- `templates/` Jinja templates for the activity detail page
- `assets/` CSS and static assets for the Dash app
- `tests/` pytest unit tests (fixtures in `tests/data/`)
- `docs/` Sphinx documentation

## Core Components

- `pace_view/data_parsing.py` loads TCX files and optional weather context
- `pace_view/data_cleaning.py` builds aligned dataframes
- `pace_view/physics.py` computes headwind, gradient, and virtual power
- `pace_view/digital_twin.py` predicts expected HR and drift
- `pace_view/counterfactual.py` and `pace_view/rationale.py` build explanations
- `pace_view/mining.py` mines interpretable rules using NiaARM

## Data Flow (high level)

1. Parse TCX -> activity arrays + weather
2. Clean + align -> dataframe
3. Physics features -> headwind, gradient, virtual power
4. Heart-rate model (Random Forest) -> predicted HR and drift
5. Scenario comparison + rationale -> explanation output
6. Pattern mining -> global rules across rides

## Testing

Run from repo root:

```
python -m pytest -q
```

If you use a specific interpreter:

```
<path/to/your/python/>python.exe -m pytest -q
```

## Configuration (Weather API)

If you want weather enrichment, provide an API key via environment variables:

```
WEATHER_API_KEY=<your_key_here>
```

Examples using `ContextTrainer` now resolve the key centrally via `pace_view.config.get_weather_api_key()`.
It checks the process environment first and also loads a project-root `.env` file if present.

Optional manual loading with `python-dotenv`:

```
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.getenv("WEATHER_API_KEY")
```


## Calibrating the physics model (rider constants and wind)
 
Virtual power is computed with default constants for a generic road cyclist: rider 75 kg, bicycle 10 kg, drag area `cd_a` 0.32 m², rolling resistance `crr` 0.005, air density `rho` 1.225 kg/m³, and drivetrain efficiency 0.976. On real data, virtual power deviates from measured power by rider-specific amounts, so set the constants for each athlete:
 
```python
from pace_view.core import ContextTrainer
 
trainer = ContextTrainer(
    "path/to/rides",
    physics_params={
        "rider_mass": 68,  # kg, the athlete's body mass
        "bike_mass": 8,    # kg, bicycle and equipment
        "cd_a": 0.30,      # m², about 0.25 (low, aerodynamic position) to 0.40 (upright)
        "crr": 0.004,      # about 0.003 (race tyres, smooth asphalt) to 0.008 (rough roads)
        "rho": 1.20,       # kg/m³, lower at altitude and in hot weather
    },
)
trainer.fit()
```
 
1. **Masses first.** Enter the athlete's body mass and the mass of the bicycle and equipment. On the example rides, 10 kg more or less changes the mean virtual power by about 8%.
2. **Drag and rolling resistance, if you have a power meter.** `fit()` writes `history_cache.csv` to the ride folder, with `time`, `ride_id`, `speed_mps`, `grad` (gradient), and `virtual_power` for every trackpoint. Compare `virtual_power` with your measured power on flat sections (`abs(grad) < 0.02`). If virtual power is too low or too high mainly at high speeds, increase or decrease `cd_a`; if mainly at low speeds, adjust `crr`. Fit again and repeat until both agree on average.
3. **Wind.** Wind enters virtual power only if weather data are available. Either set `WEATHER_API_KEY` (see above), or put a file `<ride>.tcx.weather.csv` next to each TCX file, with one row per trackpoint and the columns `temp` (°C), `hum` (%), `wspd` (km/h), and `wdir` (degrees, the direction the wind blows from), for example from a nearby weather station. Without weather data, wind is treated as calm, so rides in strong wind deviate more.
 
All results of PACE-VIEW are exploratory, model-based estimates. Calibration reduces, but does not remove, the uncertainty of virtual power.


## 🖼️ Dashboard Preview

These screenshots show the main views provided by the example dashboard and activity detail page.

### Overview dashboard
![PACE-VIEW overview dashboard](.github/img/pace-view-dashboard-overview.png)
The main dashboard combines session-level summary cards, dataset metadata, an activity list, and quick access to detailed explanations for individual rides.

### HR Zone Mix
![PACE-VIEW HR zone mix visualization](.github/img/pace-view-dashboard-hr-zones.png)
This view summarizes how training time is distributed across heart-rate zones over a selectable time window.

### Efficiency Over Time
![PACE-VIEW efficiency over time visualization](.github/img/pace-view-dashboard-efficiency.png)
This chart tracks speed-per-heartbeat efficiency across sessions and overlays a rolling trend to make longer-term changes easier to spot.

### HR vs Speed x Duration
![PACE-VIEW HR vs speed x duration heatmap](.github/img/pace-view-dashboard-heatmap.png)
This heatmap highlights how average heart rate changes across combinations of ride duration and average speed.

### Single-activity explanation page
![PACE-VIEW single activity explanation page](.github/img/pace-view-single-activity.png)
The activity detail page brings together the heart-rate modelling conclusion, session metrics, and rationale cards that explain why a ride felt the way it did.


## 🔑 License

This package is distributed under the MIT License. This license can be found online
at <http://www.opensource.org/licenses/MIT>.

## Disclaimer

This framework is provided as-is, and there are no guarantees that it fits your purposes or that it is bug-free. Use it at your own risk!

## 📖 Further read
[1] [Awesome Computational Intelligence in Sports](https://github.com/firefly-cpp/awesome-computational-intelligence-in-sports)

## 🔗 Related packages/frameworks

[1] [sport-activities-features: A minimalistic toolbox for extracting features from sports activity files written in Python](https://github.com/firefly-cpp/sport-activities-features)

[2] [ast-tdl: Training Description Language for Artificial Sport Trainer](https://github.com/firefly-cpp/ast-tdl)

[3] [NiaAML: A framework for Automated Machine Learning based on nature-inspired algorithms for optimization](https://github.com/firefly-cpp/niaaml)

## 📝 References

Fister Jr, I., Fister, I., Iglesias, A., Galvez, A., Deb, S., & Fister, D. (2021). On deploying the Artificial Sport
Trainer into practice. arXiv preprint [arXiv:2109.13334](https://arxiv.org/abs/2109.13334).

Fister Jr, I., Salcedo-Sanz, S., Iglesias, A., Fister, D., Gálvez, A., & Fister, I. (2021). New Perspectives in the
Development of the Artificial Sport Trainer. Applied Sciences, 11(23), 11452.
DOI: [10.3390/app112311452](https://doi.org/10.3390/app112311452)

## 🫂 Contributors

Thanks goes to these wonderful people ([emoji key](https://allcontributors.org/en/reference/emoji-key/)):

<!-- ALL-CONTRIBUTORS-LIST:START - Do not remove or modify this section -->
<!-- prettier-ignore-start -->
<!-- markdownlint-disable -->
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/packi05"><img src="https://avatars.githubusercontent.com/u/102313782?v=4&size=100" width="100px" height="100px" alt="Sebastian Pack"/><br /><sub><b>Sebastian Pack</b></sub></a><br /><a href="https://github.com/firefly-cpp/pace_view/issues?q=author%3Apacki05" title="Bug reports">🐛</a> <a href="https://github.com/firefly-cpp/pace_view/commits?author=packi05" title="Code">💻</a> <a href="https://github.com/firefly-cpp/pace_view/commits?author=packi05" title="Documentation">📖</a> <a href="#design-packi05" title="Design">🎨</a> <a href="#maintenance-packi05" title="Maintenance">🚧</a> <a href="#mentoring-packi05" title="Mentoring">🧑‍🏫</a> <a href="#platform-packi05" title="Packaging/porting to new platform">📦</a> <a href="#content-packi05" title="Content">🖋</a></td>
      <td align="center" valign="top" width="14.28%"><a href="https://github.com/sguertl"><img src="https://avatars.githubusercontent.com/u/9405798?v=4&size=100" width="100px" height="100px" alt="Sebastian Gürtl"/><br /><sub><b>Sebastian Gürtl</b></sub></a><br /><a href="https://github.com/firefly-cpp/pace_view/issues?q=author%3Asguertl" title="Bug reports">🐛</a> <a href="https://github.com/firefly-cpp/pace_view/commits?author=sguertl" title="Code">💻</a> <a href="https://github.com/firefly-cpp/pace_view/commits?author=sguertl" title="Documentation">📖</a> <a href="#design-sguertl" title="Design">🎨</a> <a href="#maintenance-sguertl" title="Maintenance">🚧</a> <a href="#mentoring-sguertl" title="Mentoring">🧑‍🏫</a> <a href="#platform-sguertl" title="Packaging/porting to new platform">📦</a> <a href="#content-sguertl" title="Content">🖋</a></td>
      <td align="center" valign="top" width="14.28%"><a href="http://www.iztok.xyz"><img src="https://avatars.githubusercontent.com/u/1633361?v=4&size=100" width="100px" height="100px" alt="Iztok Fister Jr."/><br /><sub><b>Iztok Fister Jr.</b></sub></a><br /><a href="https://github.com/firefly-cpp/pace_view/commits?author=firefly-cpp" title="Documentation">📖</a> <a href="#mentoring-firefly-cpp" title="Mentoring">🧑‍🏫</a> <a href="#maintenance-firefly-cpp" title="Maintenance">🚧</a></td>
    </tr>
  </tbody>
</table>

<!-- markdownlint-restore -->
<!-- prettier-ignore-end -->

<!-- ALL-CONTRIBUTORS-LIST:END -->

This project follows the [all-contributors](https://github.com/all-contributors/all-contributors) specification. Contributions of any kind welcome!