from pydantic import BaseModel, Field, field_validator


class RiverFlowStats(BaseModel):
    Q10: float = Field(..., gt=0, description="10th percentile flow m³/s")
    Q50: float = Field(..., gt=0)
    Q90: float = Field(..., gt=0)
    Q95: float = Field(..., gt=0)


class BackgroundWQ(BaseModel):
    BOD_mg_l: float = Field(..., ge=0, le=50)
    TAN_mg_l: float = Field(..., ge=0, le=20)
    DO_mg_l: float = Field(..., ge=0, le=15)
    temperature_c: float = Field(..., ge=0, le=30)
    pH: float = Field(..., ge=6.0, le=9.0)


class CSOQuality(BaseModel):
    BOD_mg_l: float = Field(..., ge=0, le=500)
    TAN_mg_l: float = Field(..., ge=0, le=100)
    DO_mg_l: float = Field(..., ge=0, le=5)


class CSORun(BaseModel):
    cso_spills: list[dict]
    river_flow_stats: RiverFlowStats
    background_wq: BackgroundWQ
    cso_quality: CSOQuality
    fishery_type: str = "cyprinid"
    river_width_m: float = Field(default=10.0, ge=1, le=100)
    river_slope: float = Field(default=0.001, ge=0.0001, le=0.1)

    @field_validator("fishery_type")
    @classmethod
    def valid_fishery(cls, value: str) -> str:
        if value not in ("salmonid", "cyprinid"):
            raise ValueError("Must be salmonid or cyprinid")
        return value


class AssessmentResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    impact_class: str
    summary: str
    p99_assessment: dict
    fis_assessment: dict
    baseline_comparison: dict
    chart_data: dict
    model_info: dict
