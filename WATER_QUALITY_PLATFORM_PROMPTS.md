# Water Quality Platform — Standalone Build Plan
# Goal: Impress recruiters. Live demo + upload your own CSV.
# Stack: React (GitHub Pages) + FastAPI (Render free tier)
# Cost: £0

================================================================================
ARCHITECTURE
================================================================================

┌─────────────────────────────────────────────────────┐
│  GitHub Pages                                        │
│  React UI                                            │
│  ├── /          Hero + methodology                   │
│  ├── /demo      Pre-computed demo (no API needed)    │
│  └── /run       Upload CSV → call API → show results │
└───────────────────────┬─────────────────────────────┘
                        │ HTTPS POST (JSON)
┌───────────────────────▼─────────────────────────────┐
│  Render.com (free tier)                              │
│  FastAPI                                             │
│  POST /assess   → runs UPM model → returns report   │
│  GET  /demo     → returns pre-computed demo data     │
│  GET  /health   → "ok" (keeps service warm)         │
└─────────────────────────────────────────────────────┘

Repo structure:
water-quality-platform/
├── backend/                  # FastAPI + UPM model
│   ├── app/
│   │   ├── main.py
│   │   ├── model/
│   │   │   ├── upm_model.py
│   │   │   ├── bod_ammonia.py
│   │   │   ├── fis_assessment.py
│   │   │   └── impact_classifier.py
│   │   ├── schemas.py
│   │   └── demo_data.py      # hardcoded demo response
│   ├── tests/
│   ├── requirements.txt
│   └── render.yaml           # Render deployment config
└── frontend/                 # React UI
    ├── src/
    │   ├── pages/
    │   │   ├── Home.jsx
    │   │   ├── Demo.jsx
    │   │   └── Run.jsx
    │   ├── components/
    │   │   ├── DoSagChart.jsx
    │   │   ├── BodChart.jsx
    │   │   ├── FisChart.jsx
    │   │   ├── ImpactBadge.jsx
    │   │   ├── ResultsPanel.jsx
    │   │   ├── UploadForm.jsx
    │   │   └── MethodologyCard.jsx
    │   ├── api.js             # API client
    │   └── App.jsx
    ├── public/
    │   └── demo_output.json   # pre-computed demo (copy from files above)
    ├── vite.config.js
    └── package.json

================================================================================
WHAT A RECRUITER SEES
================================================================================

PAGE 1 — Home (/)
- What the model does and why it matters (2 paragraphs)
- The regulatory context (SOAF, UPM, Environment Agency)
- CEnv competencies demonstrated (chips: A1 A2 A3 B2 C1 C2 D1)
- Two CTAs: "View live demo" and "Run with your data"
- Link to GitHub repo

PAGE 2 — Live Demo (/demo)
- Loads from demo_output.json — no API call needed
- DO sag curve chart (Plotly)
- BOD decay chart (Plotly)
- Acute event timeseries (Plotly)
- Impact classification badge
- Regulatory summary table (99th %ile + FIS)
- "What this means" plain English explanation

PAGE 3 — Run Model (/run)
- Upload form: CSO spills CSV + river parameters form
- Shows exactly what CSV format is expected (with download template button)
- Calls Render API → streams results
- Same charts and tables as Demo page
- "Waking up..." message if API is cold (Render free tier sleeps)

================================================================================
PROMPT A — Backend (send to Codex first)
================================================================================

---PROMPT START---

Build a FastAPI backend for a river water quality model following UK Urban
Pollution Management (UPM) methodology. This will be deployed to Render.com.

## Repo: water-quality-platform/backend/

---

## FILE: app/model/bod_ammonia.py

Implement these functions exactly:

```python
import numpy as np

def do_saturation(temperature_c: float) -> float:
    """DO saturation (mg/L). Formula: 468 / (31.6 + T)"""

def estimate_river_hydraulics(flow_m3s: float, width_m: float = 10.0,
                               slope: float = 0.001) -> dict:
    """
    Manning's equation (n=0.035 for natural channel):
    A = width * depth, R ≈ depth (wide channel), Q = A * (R^(2/3) * S^0.5) / n
    Solve for depth given Q. Returns {"velocity_m_s": float, "depth_m": float}
    """

def mixing_concentration(q_river: float, c_river: float,
                         q_cso: float, c_cso: float) -> float:
    """
    Mass balance at CSO discharge point.
    C_mix = (Q_river * C_river + Q_cso * C_cso) / (Q_river + Q_cso)
    """

def simulate_bod_decay(bod_mix: float, distance_m: np.ndarray,
                        velocity_m_s: float,
                        k_deoxygenation: float = 0.3) -> np.ndarray:
    """
    BOD(x) = BOD_mix * exp(-k_d * x / (U * 86400))
    k_d in /day, U in m/s, x in m. Returns mg/L at each distance.
    """

def calculate_unionised_ammonia(tan_mg_l: float, temperature_c: float,
                                  pH: float) -> float:
    """
    pKa = 0.09018 + 2729.92 / (temperature_c + 273.15)
    NH3 = TAN / (1 + 10^(pKa - pH))
    Returns un-ionised NH3 in mg/L.
    """

def simulate_do_profile(do_mix: float, bod_mix: float,
                         temperature_c: float, velocity_m_s: float,
                         depth_m: float, distance_m: np.ndarray,
                         k_deoxygenation: float = 0.3,
                         k_reaeration: float | None = None) -> np.ndarray:
    """
    Streeter-Phelps dissolved oxygen sag equation.

    DO_sat = do_saturation(temperature_c)
    D_0 = DO_sat - do_mix
    t(x) = x / (velocity_m_s * 86400)  [convert m/s and m to days]

    If k_reaeration is None, use O'Connor-Dobbins:
      k_r = 3.93 * sqrt(velocity_m_s) / depth_m^1.5

    DO(t) = DO_sat
            - D_0 * exp(-k_r * t)
            - (k_d * BOD_0 / (k_r - k_d)) * (exp(-k_d*t) - exp(-k_r*t))

    Clip output to [0, DO_sat]. Return np.ndarray in mg/L.
    Handle edge case: if k_r == k_d, add small epsilon to k_r.
    """
```

---

## FILE: app/model/fis_assessment.py

```python
import numpy as np
import pandas as pd

FISHERY_STANDARDS = {
    "salmonid":  {"stress": 6.0, "acute": 5.0},
    "cyprinid":  {"stress": 5.0, "acute": 4.0},
}

def assess_99th_percentile(values: np.ndarray, standard: float,
                            direction: str = "below") -> dict:
    """
    direction="below": exceedance if p99 value < standard (DO)
    direction="above": exceedance if p99 value > standard (NH3)

    Returns:
    {
      "p99_value": float,
      "standard": float,
      "exceedance": bool,
      "margin": float   # positive = safe margin, negative = breach
    }
    """

def detect_stress_events(do_series: np.ndarray,
                          threshold: float,
                          timestep_hours: float = 1.0) -> list[dict]:
    """
    Find contiguous periods where DO < threshold.
    Returns list of events: [{"duration_hours": float, "min_do": float,
                               "severity_mg_l": float}, ...]
    severity = threshold - min_do (how far below threshold)
    """

def assess_fis(do_series: np.ndarray, fishery_type: str = "cyprinid",
               timestep_hours: float = 1.0,
               n_years: float = 1.0) -> dict:
    """
    Assess Fundamental Intermittent Standards (FIS).
    Use detect_stress_events() with acute threshold.

    FIS standard met if ALL true:
      - events_per_year <= 3
      - mean_duration_hours <= 6
      - No single event > 24 hours

    Returns:
    {
      "events_detected": int,
      "events_per_year": float,
      "mean_duration_hours": float,
      "max_duration_hours": float,
      "max_severity_mg_l": float,
      "fis_standard_met": bool,
      "fishery_type": str,
      "thresholds": {"stress": float, "acute": float}
    }
    """
```

---

## FILE: app/model/impact_classifier.py

```python
def classify_impact(baseline_exceedance_pct: float,
                    cso_exceedance_pct: float,
                    baseline_fis: dict,
                    cso_fis: dict) -> dict:
    """
    Impact class based on increase in exceedance frequency:
      Low:         increase < 0.5%
      Moderate:    0.5% – 2.0%  OR  FIS events increase but standard still met
      Significant: 2.0% – 5.0%  OR  FIS standard changes from met to not met
      Severe:      > 5.0%        OR  events_per_year > 3x baseline

    Returns:
    {
      "impact_class": str,
      "exceedance_increase_pct": float,
      "fis_impact": str,     # "No change" / "Worsened" / "Standard breached"
      "summary": str         # plain English, 1 sentence
    }
    """
```

---

## FILE: app/model/upm_model.py

```python
import numpy as np
import pandas as pd
from .bod_ammonia import *
from .fis_assessment import assess_99th_percentile, assess_fis
from .impact_classifier import classify_impact

ASSESSMENT_DISTANCES = np.array([0, 100, 250, 500, 750, 1000,
                                  1500, 2000, 3000, 4000, 5000])

def run_single_scenario(river_flow_m3s: float,
                         background_wq: dict,
                         cso_flow_m3s: float,
                         cso_quality: dict,
                         river_width_m: float,
                         river_slope: float,
                         fishery_type: str) -> dict:
    """
    Run UPM assessment for a single river flow value.
    Returns DO and NH3 profiles, plus FIS assessment on DO timeseries.

    Steps:
    1. estimate_river_hydraulics() for total flow (river + CSO)
    2. mixing_concentration() for BOD, TAN, DO at discharge point
    3. simulate_do_profile() across ASSESSMENT_DISTANCES
    4. simulate_bod_decay() across ASSESSMENT_DISTANCES
    5. calculate_unionised_ammonia() at each distance
       (use temperature from background_wq, pH from background_wq,
        TAN from decay similar to BOD decay rate / 2)
    6. Return profiles dict
    """

def run_monte_carlo(background_wq: dict,
                    river_flow_stats: dict,
                    cso_spills: list[dict],
                    cso_quality: dict,
                    river_width_m: float = 10.0,
                    river_slope: float = 0.001,
                    fishery_type: str = "cyprinid",
                    n_iterations: int = 1000) -> dict:
    """
    Monte Carlo simulation. For each iteration:
    1. Sample river flow from log-normal distribution fitted to
       Q10, Q50, Q90, Q95 stats (use scipy.stats.lognorm.fit)
    2. Sample CSO flow from the provided spills timeseries
       (random event from non-zero flows)
    3. run_single_scenario()
    4. Collect minimum DO at 500m downstream for each iteration

    After n_iterations:
    - Assess 99th percentile on collected min DO values
    - Build DO profile using median river flow scenario
    - Build DO timeseries using top 20 events for FIS assessment

    Returns full result dict used by the API response.
    """

def build_chart_data(do_profile: np.ndarray,
                     bod_profile: np.ndarray,
                     nh3_profile: np.ndarray,
                     do_baseline: np.ndarray,
                     mc_do_values: np.ndarray,
                     do_standard: float) -> dict:
    """
    Build chart data ready for JSON serialisation.
    Returns:
    {
      "do_profile": {"distances_m": list, "do_cso_mg_l": list,
                     "do_baseline_mg_l": list, "do_standard_mg_l": float,
                     "critical_distance_m": float, "recovery_distance_m": float},
      "bod_profile": {"distances_m": list, "bod_cso_mg_l": list,
                      "bod_baseline_mg_l": list},
      "nh3_profile": {"distances_m": list, "nh3_cso_mg_l": list,
                      "nh3_standard_mg_l": float},
      "monte_carlo": {"bins": list, "counts": list, "p10": float,
                      "p50": float, "p90": float, "standard_line": float}
    }
    """
```

---

## FILE: app/schemas.py

```python
from pydantic import BaseModel, Field, validator

class RiverFlowStats(BaseModel):
    Q10: float = Field(..., gt=0, description="10th percentile flow m³/s")
    Q50: float = Field(..., gt=0)
    Q90: float = Field(..., gt=0)
    Q95: float = Field(..., gt=0)

class BackgroundWQ(BaseModel):
    BOD_mg_l: float = Field(..., ge=0, le=50)
    TAN_mg_l: float = Field(..., ge=0, le=20)
    DO_mg_l:  float = Field(..., ge=0, le=15)
    temperature_c: float = Field(..., ge=0, le=30)
    pH: float = Field(..., ge=6.0, le=9.0)

class CSOQuality(BaseModel):
    BOD_mg_l: float = Field(..., ge=0, le=500)
    TAN_mg_l: float = Field(..., ge=0, le=100)
    DO_mg_l:  float = Field(..., ge=0, le=5)

class CSORun(BaseModel):
    # User uploads as CSV — backend receives as list
    # Each row: {"datetime": "2020-01-01T06:00", "flow_m3s": 0.12}
    cso_spills: list[dict]
    river_flow_stats: RiverFlowStats
    background_wq: BackgroundWQ
    cso_quality: CSOQuality
    fishery_type: str = "cyprinid"
    river_width_m: float = Field(default=10.0, ge=1, le=100)
    river_slope: float = Field(default=0.001, ge=0.0001, le=0.1)

    @validator("fishery_type")
    def valid_fishery(cls, v):
        assert v in ("salmonid", "cyprinid"), "Must be salmonid or cyprinid"
        return v

class AssessmentResponse(BaseModel):
    impact_class: str
    summary: str
    p99_assessment: dict
    fis_assessment: dict
    baseline_comparison: dict
    chart_data: dict
    model_info: dict
```

---

## FILE: app/demo_data.py

Create a hardcoded DEMO_RESPONSE dict that matches AssessmentResponse exactly.
Use these values (copy from water_quality_demo.json provided separately).
This is returned by GET /demo without running the model.
The demo_data.py file imports nothing from the model — it is pure data.

```python
DEMO_RESPONSE = {
    "impact_class": "Moderate",
    "summary": "CSO discharge increases dissolved oxygen exceedance frequency by 1.2%, with 3 acute stress events per year. FIS standard marginally not met. Investment in storage or treatment is recommended.",
    "p99_assessment": {
        "DO":  {"p99_value": 6.8, "standard": 6.0, "exceedance": False, "margin": 0.8},
        "NH3": {"p99_value": 0.019, "standard": 0.025, "exceedance": False, "margin": 0.006}
    },
    "fis_assessment": {
        "events_detected": 14, "events_per_year": 3.1,
        "mean_duration_hours": 5.2, "max_duration_hours": 11.4,
        "max_severity_mg_l": 1.8, "fis_standard_met": False,
        "fishery_type": "cyprinid",
        "thresholds": {"stress": 5.0, "acute": 4.0}
    },
    "baseline_comparison": {
        "baseline_exceedance_pct": 0.4, "cso_exceedance_pct": 1.6,
        "exceedance_increase_pct": 1.2, "net_impact_class": "Moderate"
    },
    "chart_data": {
        "do_profile": {
            "distances_m":      [0,100,250,500,750,1000,1500,2000,3000,4000,5000],
            "do_baseline_mg_l": [9.4,9.4,9.3,9.3,9.3,9.3,9.4,9.4,9.4,9.4,9.4],
            "do_cso_mg_l":      [7.1,6.2,5.6,5.4,5.5,5.8,6.4,7.0,7.9,8.6,9.1],
            "do_standard_mg_l": 6.0,
            "critical_distance_m": 500,
            "recovery_distance_m": 3800
        },
        "bod_profile": {
            "distances_m":      [0,100,250,500,750,1000,1500,2000,3000,4000,5000],
            "bod_baseline_mg_l":[3.1,3.0,2.9,2.8,2.7,2.6,2.5,2.4,2.2,2.1,2.0],
            "bod_cso_mg_l":     [18.4,14.2,10.1,7.2,5.5,4.4,3.2,2.7,2.2,2.0,1.9],
            "bod_standard_mg_l": 5.0
        },
        "nh3_profile": {
            "distances_m":       [0,100,250,500,750,1000,1500,2000,3000,4000,5000],
            "nh3_baseline_mg_l": [0.004,0.004,0.004,0.004,0.004,0.004,0.004,0.004,0.004,0.004,0.004],
            "nh3_cso_mg_l":      [0.021,0.019,0.017,0.015,0.013,0.012,0.010,0.009,0.007,0.006,0.005],
            "nh3_standard_mg_l": 0.025
        },
        "monte_carlo": {
            "bins":   [4.5,5.0,5.5,6.0,6.5,7.0,7.5,8.0,8.5,9.0],
            "counts": [12,28,67,143,218,241,172,84,27,8],
            "p10": 5.8, "p50": 7.1, "p90": 8.3,
            "standard_line": 6.0
        }
    },
    "model_info": {
        "methodology": "Urban Pollution Management (UPM) v2",
        "regulatory_framework": "Storm Overflow Assessment Framework (SOAF)",
        "monte_carlo_runs": 1000,
        "fishery_type": "Cyprinid",
        "season": "Summer (worst case)"
    }
}
```

---

## FILE: app/main.py

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import CSORun, AssessmentResponse
from .demo_data import DEMO_RESPONSE
from .model.upm_model import run_monte_carlo

app = FastAPI(
    title="Water Quality Assessment API",
    description="UPM-based CSO impact assessment following SOAF guidance",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten after launch
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/demo", response_model=AssessmentResponse)
def demo():
    """Return pre-computed demo result. No model run. Instant response."""
    return DEMO_RESPONSE

@app.post("/assess", response_model=AssessmentResponse)
def assess(run: CSORun):
    """
    Run full UPM Monte Carlo assessment.
    Validates inputs, runs model, returns result.
    Raises 422 on invalid inputs (handled by Pydantic automatically).
    Raises 500 with clear message if model fails.
    """
    try:
        result = run_monte_carlo(
            background_wq=run.background_wq.dict(),
            river_flow_stats=run.river_flow_stats.dict(),
            cso_spills=run.cso_spills,
            cso_quality=run.cso_quality.dict(),
            river_width_m=run.river_width_m,
            river_slope=run.river_slope,
            fishery_type=run.fishery_type,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model error: {str(e)}")
```

---

## FILE: requirements.txt

```
fastapi==0.110.0
uvicorn[standard]==0.29.0
pydantic==2.6.4
numpy==1.26.4
pandas==2.2.1
scipy==1.13.0
```

---

## FILE: render.yaml

```yaml
services:
  - type: web
    name: water-quality-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    plan: free
```

---

## Tests: tests/test_model.py

Write tests for:
1. do_saturation(10) returns value between 11.0 and 11.6
2. do_saturation(20) returns value between 8.8 and 9.3
3. calculate_unionised_ammonia(1.0, 15, 7.5) returns value between 0.02 and 0.06
4. simulate_do_profile() — DO profile shows sag then recovery (min is NOT at index 0)
5. simulate_do_profile() — all values in [0, DO_sat]
6. detect_stress_events() — finds events correctly in synthetic timeseries
7. assess_fis() — returns correct structure
8. run_single_scenario() — returns dict with "do_profile" key
9. GET /health returns 200
10. GET /demo returns 200 and has "impact_class" key
11. POST /assess with valid payload returns 200
12. POST /assess with BOD_mg_l=-1 returns 422

## Acceptance criteria
- All 12 tests pass
- GET /demo returns instantly (no model run)
- POST /assess completes within 30 seconds for 1000 iterations
- uvicorn app.main:app starts without error

---PROMPT END---

================================================================================
PROMPT B — Frontend (send AFTER backend is deployed to Render)
================================================================================

You need the Render API URL before running this prompt.
After deploying to Render, you get a URL like:
https://water-quality-api.onrender.com
Put that in the VITE_API_URL below.

---PROMPT START---

Build a React frontend for a river water quality assessment tool.
Hosted on GitHub Pages. Calls a FastAPI backend on Render.com.

## Repo: water-quality-platform/frontend/

## Environment variable
Create frontend/.env:
VITE_API_URL=https://water-quality-api.onrender.com

Create frontend/.env.example (commit this, not .env):
VITE_API_URL=https://your-render-url.onrender.com

---

## FILE: src/api.js

```javascript
const BASE = import.meta.env.VITE_API_URL;

export async function fetchDemo() {
  const res = await fetch(`${BASE}/demo`);
  if (!res.ok) throw new Error("Demo fetch failed");
  return res.json();
}

export async function runAssessment(payload) {
  const res = await fetch(`${BASE}/assess`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Assessment failed");
  }
  return res.json();
}

export async function pingApi() {
  try {
    const res = await fetch(`${BASE}/health`, { signal: AbortSignal.timeout(3000) });
    return res.ok;
  } catch { return false; }
}
```

---

## FILE: src/components/DoSagChart.jsx

Plotly line chart. Props: { doProfile }

doProfile shape:
{ distances_m, do_cso_mg_l, do_baseline_mg_l, do_standard_mg_l,
  critical_distance_m, recovery_distance_m }

Render THREE traces:
1. "Baseline DO" — solid green line
2. "With CSO discharge" — solid red/amber line
3. "DO Standard (6.0 mg/L)" — dashed white line

Add vertical annotations:
- "Critical point" at critical_distance_m (dashed red vertical line)
- "Recovery" at recovery_distance_m (dashed green vertical line)

Fill area below standard line with red/10% opacity.

Chart config:
- Dark background: #0a0f1e
- Grid lines: rgba(255,255,255,0.06)
- Title: "Dissolved Oxygen Downstream of CSO Discharge"
- X label: "Distance downstream (m)"
- Y label: "DO (mg/L)"
- Y range: [0, 12]
- Responsive width

---

## FILE: src/components/BodChart.jsx

Plotly line chart. Props: { bodProfile }

Two traces: "Baseline BOD" (green), "With CSO" (orange)
Dashed line at BOD standard 5.0 mg/L.
Same dark styling as DoSagChart.
Title: "BOD Decay Downstream of CSO Discharge"

---

## FILE: src/components/MonteCarloChart.jsx

Plotly bar chart (histogram). Props: { monteCarlo }

monteCarlo shape: { bins, counts, p10, p50, p90, standard_line }

Render:
- Bar chart of the DO distribution (bins on X, counts on Y)
- Colour bars: green if bin > standard_line, red if below
- Vertical dashed line at standard_line labelled "Standard (6.0 mg/L)"
- Vertical lines at p10, p50, p90 labelled with values
- Title: "Distribution of 99th Percentile DO — 1000 Monte Carlo Runs"
- Subtitle text below: "Bars left of the standard line = regulatory risk"

---

## FILE: src/components/ImpactBadge.jsx

Large, prominent badge. Props: { impactClass }

Colours:
- Low:         bg=#052e16, text=#4ade80, border=#166534
- Moderate:    bg=#451a03, text=#fb923c, border=#9a3412
- Significant: bg=#431407, text=#f97316, border=#c2410c
- Severe:      bg=#450a0a, text=#f87171, border=#991b1b

Renders as a pill with the class name and a coloured left border accent.
Large font (20px), font-mono.

---

## FILE: src/components/RegulatoryTable.jsx

Props: { p99Assessment, fisAssessment }

Two sections in one component:

Section A — 99th Percentile Standards table:
| Parameter | 99th %ile Value | Standard | Margin | Status |
| DO (mg/L) | 6.8 | 6.0 | +0.8 | ✓ Pass |
| NH3 (mg/L)| 0.019 | 0.025 | +0.006 | ✓ Pass |

Section B — FIS Assessment table:
| Metric | Result | Standard | Status |
| Events per year | 3.1 | ≤ 3 | ✗ Marginal |
| Mean event duration | 5.2 hrs | ≤ 6 hrs | ✓ Pass |
| Max event duration | 11.4 hrs | ≤ 24 hrs | ✓ Pass |

Pass = green text. Fail/Marginal = amber text. Colour-coded cells.

---

## FILE: src/components/UploadForm.jsx

This is the key interactive component. Props: { onSubmit, isLoading }

SECTION 1 — CSV Upload
Label: "CSO Spill Timeseries (CSV)"
Expected format: two columns, datetime and flow_m3s
Show format example:
  datetime,flow_m3s
  2020-01-15T06:00,0.12
  2020-01-15T07:00,0.28
  2020-01-15T08:00,0.31

Add "Download template CSV" button that creates and downloads a 10-row example.

File input → parse CSV client-side using PapaParse.
Validate: must have "datetime" and "flow_m3s" columns. Show error if not.

SECTION 2 — River Parameters (form fields with defaults)
All fields have sensible UK defaults pre-filled:

River flow statistics (m³/s):
- Q10 (low flow): default 0.8
- Q50 (median):   default 2.1
- Q90 (high):     default 5.4
- Q95:            default 8.2

Background water quality (upstream):
- BOD (mg/L):     default 3.2
- TAN (mg/L):     default 0.8
- DO (mg/L):      default 9.5
- Temperature (°C): default 13.0
- pH:             default 7.4

CSO discharge quality:
- BOD (mg/L):     default 180
- TAN (mg/L):     default 28
- DO (mg/L):      default 1.5

River geometry:
- Width (m):      default 10
- Slope:          default 0.001

Fishery type: radio buttons — Cyprinid (default) / Salmonid

SECTION 3 — Submit
Button: "Run Assessment"
While loading: show spinner + "Running 1000 simulations..."
Disable button while loading.

SECTION 4 — API status indicator (small, bottom of form)
On mount, call pingApi(). If API is sleeping show:
"⚡ API warming up — first run may take ~30 seconds"
If API is awake: "● API ready"

---

## FILE: src/components/ResultsPanel.jsx

Props: { result }

Renders the full assessment results in this order:
1. ImpactBadge (large, at top)
2. result.summary text (italic, slate coloured)
3. DoSagChart
4. BodChart
5. MonteCarloChart
6. RegulatoryTable
7. Plain English explanation card:
   Title: "What this means"
   Body: 2-3 sentences explaining the result in non-technical language.
   Generate the text from the data:
   e.g. "The CSO discharge reduces dissolved oxygen at the critical point to
   [X] mg/L — [above/below] the [fishery] standard of [Y] mg/L.
   [N] acute stress events were detected per year..."

---

## FILE: src/pages/Home.jsx

Dark, professional landing page. Sections in order:

HERO:
- Headline: "River Water Quality Assessment"
- Subheadline: "UPM-based CSO impact modelling for SOAF compliance"
- Two buttons: "View live demo →" and "Run with your data →"
- Small text: "Open source · Built on UK UPM methodology · SOAF aligned"

WHAT IT DOES (3 columns):
Column 1 — "River Process Simulation"
"Models BOD decay, ammonia transformation, and dissolved oxygen depletion
and recovery downstream of CSO discharge points using Streeter-Phelps equations."

Column 2 — "Regulatory Assessment"
"Implements both 99th percentile chronic standards and Fundamental Intermittent
Standards (FIS) for acute ecological stress, aligned with Environment Agency
SOAF guidance."

Column 3 — "Investment Decision Support"
"Classifies environmental impact Low → Severe and quantifies the exceedance
frequency increase, enabling defensible investment decisions for CSO mitigation."

COMPETENCIES (for CEnv / technical recruiters):
Title: "Competencies demonstrated"
Show coloured chips: A1 A2 A3 B2 C1 C2 D1
Below: small text explaining what each means in context of this project.

GITHUB LINK:
Card with GitHub icon, repo name, star count placeholder.
"View source, methodology notes, and synthetic data →"

---

## FILE: src/pages/Demo.jsx

Fetches from GET /demo on mount.
Shows loading state while fetching.
Renders ResultsPanel once data arrives.
Top of page: banner "This is a pre-computed demonstration using synthetic UK river data."
Bottom: link to /run — "Run with your own data →"

---

## FILE: src/pages/Run.jsx

Two-column layout on desktop, single column on mobile.
Left column (40%): UploadForm
Right column (60%): ResultsPanel (hidden until result arrives)

On submit:
1. Show loading state in right column
2. Call runAssessment(payload)
3. If success: show ResultsPanel with results
4. If error: show error card with the error message and a "Try again" button

Top of page: link back to /demo

---

## FILE: src/App.jsx

```jsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Home from './pages/Home';
import Demo from './pages/Demo';
import Run from './pages/Run';

export default function App() {
  return (
    <BrowserRouter basename="/water-quality-platform">
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/demo" element={<Demo />} />
        <Route path="/run" element={<Run />} />
      </Routes>
    </BrowserRouter>
  );
}
```

---

## FILE: vite.config.js

```javascript
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  base: '/water-quality-platform/',
});
```

---

## FILE: package.json dependencies

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.22.0",
    "plotly.js-dist-min": "^2.30.0",
    "react-plotly.js": "^2.6.0",
    "papaparse": "^5.4.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "tailwindcss": "^3.4.1",
    "autoprefixer": "^10.4.18",
    "postcss": "^8.4.35",
    "vite": "^5.1.4"
  }
}
```

---

## Design system (apply consistently across all pages)

Background:    #0a0f1e
Surface cards: #0d1422
Border:        rgba(255,255,255,0.07)
Accent green:  #63dcb4
Text primary:  #e8eaf0
Text muted:    #718096
Font body:     DM Sans (Google Fonts)
Font mono:     Space Mono (Google Fonts)

All Plotly charts:
  paper_bgcolor: "rgba(0,0,0,0)"
  plot_bgcolor: "rgba(0,0,0,0)"
  font.color: "#e8eaf0"
  gridcolor: "rgba(255,255,255,0.06)"

---

## Acceptance criteria
- / loads without error
- /demo fetches from API and renders all 3 charts
- /run — upload a CSV, fill form, click Run → results appear
- API sleeping message shows correctly on /run
- CSV template downloads correctly
- All Plotly charts render on mobile (responsive)
- No console errors on any page

---PROMPT END---

================================================================================
DEPLOYMENT STEPS (do these between Prompt A and Prompt B)
================================================================================

STEP 1 — Create GitHub repo
  Name: water-quality-platform
  Public: yes
  No README (you'll push your own)

STEP 2 — Push backend
  cd water-quality-platform
  git init && git add . && git commit -m "feat: UPM water quality model + API"
  git remote add origin https://github.com/YOUR_USERNAME/water-quality-platform.git
  git push -u origin main

STEP 3 — Deploy backend to Render (free)
  1. Go to render.com → sign up with GitHub
  2. New → Web Service → connect your repo
  3. Root directory: backend
  4. Build command: pip install -r requirements.txt
  5. Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
  6. Plan: Free
  7. Deploy → wait ~3 mins
  8. Copy your URL: https://water-quality-api-xxxx.onrender.com

STEP 4 — Put your Render URL in the frontend
  Edit frontend/.env:
  VITE_API_URL=https://water-quality-api-xxxx.onrender.com

STEP 5 — Now run Prompt B (frontend)

STEP 6 — Deploy frontend to GitHub Pages
  Add to frontend/package.json:
  "scripts": {
    "build": "vite build",
    "deploy": "npm run build"
  }

  Add .github/workflows/deploy-frontend.yml:
  ---
  name: Deploy Frontend
  on:
    push:
      branches: [main]
      paths: ['frontend/**']
  jobs:
    deploy:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - uses: actions/setup-node@v4
          with: { node-version: '20' }
        - run: cd frontend && npm ci && npm run build
        - uses: peaceiris/actions-gh-pages@v3
          with:
            github_token: ${{ secrets.GITHUB_TOKEN }}
            publish_dir: frontend/dist
  ---

STEP 7 — Enable GitHub Pages
  Repo → Settings → Pages → Source: gh-pages branch
  Your platform is live at:
  https://YOUR_USERNAME.github.io/water-quality-platform/

================================================================================
HOW THIS CONNECTS TO THE MAIN ENVINTEL PORTFOLIO
================================================================================

Once this standalone platform is live, add it to the main portfolio
(envintel-platform) by updating config.js:

  {
    id: "water-quality",
    ...
    githubUrl: "https://github.com/YOUR_USERNAME/water-quality-platform",
    demoPath: null,   // external link instead
    externalDemoUrl: "https://YOUR_USERNAME.github.io/water-quality-platform",
    status: "live"
  }

Each future standalone platform (peatland, EII, adapt pathways) follows
the same pattern:
  - Its own repo: peatland-platform, eii-platform, etc.
  - Its own Render service (all free tier)
  - Its own GitHub Pages site
  - Registered in the main portfolio config.js

The portfolio site becomes the hub that links out to each platform.
