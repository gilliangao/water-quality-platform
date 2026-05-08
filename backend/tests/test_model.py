import numpy as np
from fastapi.testclient import TestClient

from app.main import app
from app.model.bod_ammonia import (
    calculate_unionised_ammonia,
    do_saturation,
    simulate_do_profile,
)
from app.model.fis_assessment import assess_fis, detect_stress_events
from app.model.upm_model import run_single_scenario

client = TestClient(app)


VALID_PAYLOAD = {
    "cso_spills": [
        {"datetime": "2020-01-15T06:00", "flow_m3s": 0.12},
        {"datetime": "2020-01-15T07:00", "flow_m3s": 0.28},
        {"datetime": "2020-01-15T08:00", "flow_m3s": 0.31},
        {"datetime": "2020-01-15T09:00", "flow_m3s": 0.0},
    ],
    "river_flow_stats": {"Q10": 0.8, "Q50": 2.1, "Q90": 5.4, "Q95": 8.2},
    "background_wq": {
        "BOD_mg_l": 3.2,
        "TAN_mg_l": 0.8,
        "DO_mg_l": 9.5,
        "temperature_c": 13.0,
        "pH": 7.4,
    },
    "cso_quality": {"BOD_mg_l": 180, "TAN_mg_l": 28, "DO_mg_l": 1.5},
    "fishery_type": "cyprinid",
    "river_width_m": 10,
    "river_slope": 0.001,
}


def test_do_saturation_10():
    assert 11.0 < do_saturation(10) < 11.6


def test_do_saturation_20():
    assert 8.8 < do_saturation(20) < 9.3


def test_calculate_unionised_ammonia():
    assert 0.005 < calculate_unionised_ammonia(1.0, 15, 7.5) < 0.02


def test_simulate_do_profile_shows_sag_then_recovery():
    distances = np.array([0, 100, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000])
    profile = simulate_do_profile(
        do_mix=8.5,
        bod_mix=20.0,
        temperature_c=13.0,
        velocity_m_s=0.3,
        depth_m=0.8,
        distance_m=distances,
    )
    assert int(np.argmin(profile)) != 0
    assert profile[-1] > np.min(profile)


def test_simulate_do_profile_within_bounds():
    distances = np.array([0, 100, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000])
    profile = simulate_do_profile(
        do_mix=8.5,
        bod_mix=20.0,
        temperature_c=13.0,
        velocity_m_s=0.3,
        depth_m=0.8,
        distance_m=distances,
    )
    do_sat = do_saturation(13.0)
    assert np.all(profile >= 0)
    assert np.all(profile <= do_sat)


def test_detect_stress_events():
    series = np.array([5.2, 3.8, 3.5, 5.1, 4.8, 3.6, 4.2, 5.3])
    events = detect_stress_events(series, threshold=4.0)
    assert len(events) == 2
    assert events[0]["duration_hours"] == 2.0
    assert events[0]["min_do"] == 3.5


def test_assess_fis_structure():
    series = np.array([5.2, 3.8, 3.5, 5.1, 4.8, 3.6, 4.2, 5.3])
    result = assess_fis(series)
    assert {
        "events_detected",
        "events_per_year",
        "mean_duration_hours",
        "max_duration_hours",
        "max_severity_mg_l",
        "fis_standard_met",
        "fishery_type",
        "thresholds",
    }.issubset(result.keys())


def test_run_single_scenario_has_do_profile():
    result = run_single_scenario(
        river_flow_m3s=2.1,
        background_wq=VALID_PAYLOAD["background_wq"],
        cso_flow_m3s=0.3,
        cso_quality=VALID_PAYLOAD["cso_quality"],
        river_width_m=10.0,
        river_slope=0.001,
        fishery_type="cyprinid",
    )
    assert "do_profile" in result


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200


def test_demo_endpoint():
    response = client.get("/demo")
    assert response.status_code == 200
    assert "impact_class" in response.json()


def test_assess_endpoint_valid_payload():
    response = client.post("/assess", json=VALID_PAYLOAD)
    assert response.status_code == 200


def test_assess_endpoint_invalid_payload():
    invalid_payload = {
        **VALID_PAYLOAD,
        "background_wq": {**VALID_PAYLOAD["background_wq"], "BOD_mg_l": -1},
    }
    response = client.post("/assess", json=invalid_payload)
    assert response.status_code == 422
