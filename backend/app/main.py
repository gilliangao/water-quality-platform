from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .demo_data import DEMO_RESPONSE
from .model.upm_model import run_monte_carlo
from .schemas import AssessmentResponse, CSORun

app = FastAPI(
    title="Water Quality Assessment API",
    description="UPM-based CSO impact assessment following SOAF guidance",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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
    """
    try:
        result = run_monte_carlo(
            background_wq=run.background_wq.model_dump(),
            river_flow_stats=run.river_flow_stats.model_dump(),
            cso_spills=run.cso_spills,
            cso_quality=run.cso_quality.model_dump(),
            river_width_m=run.river_width_m,
            river_slope=run.river_slope,
            fishery_type=run.fishery_type,
        )
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Model error: {exc}") from exc

