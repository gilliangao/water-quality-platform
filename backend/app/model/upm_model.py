import math

import numpy as np
import pandas as pd
from scipy.stats import lognorm

from .bod_ammonia import (
    calculate_unionised_ammonia,
    estimate_river_hydraulics,
    mixing_concentration,
    simulate_bod_decay,
    simulate_do_profile,
)
from .fis_assessment import FISHERY_STANDARDS, assess_99th_percentile, assess_fis
from .impact_classifier import classify_impact

ASSESSMENT_DISTANCES = np.array(
    [0, 100, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000]
)
NH3_STANDARD = 0.025
BOD_STANDARD = 5.0


def _fit_lognormal_from_quantiles(river_flow_stats: dict) -> tuple[float, float, float]:
    quantiles = np.array(
        [
            river_flow_stats["Q10"],
            river_flow_stats["Q50"],
            river_flow_stats["Q90"],
            river_flow_stats["Q95"],
        ],
        dtype=float,
    )
    probs = np.array([0.10, 0.50, 0.90, 0.95], dtype=float)
    samples = np.repeat(quantiles, 250)
    fit_shape, fit_loc, fit_scale = lognorm.fit(samples, floc=0)

    if not np.isfinite(fit_shape) or fit_scale <= 0:
        mu = math.log(river_flow_stats["Q50"])
        sigma = max(0.15, (math.log(river_flow_stats["Q95"]) - mu) / 1.64485)
        return sigma, 0.0, math.exp(mu)

    return float(fit_shape), float(fit_loc), float(fit_scale)


def _extract_active_spill_flows(cso_spills: list[dict]) -> np.ndarray:
    spill_frame = pd.DataFrame(cso_spills)
    if "flow_m3s" not in spill_frame.columns:
        raise ValueError("cso_spills must include flow_m3s")
    active = pd.to_numeric(spill_frame["flow_m3s"], errors="coerce").fillna(0.0)
    active = active[active > 0]
    if active.empty:
        raise ValueError("cso_spills must contain at least one non-zero flow_m3s value")
    return active.to_numpy(dtype=float)


def run_single_scenario(
    river_flow_m3s: float,
    background_wq: dict,
    cso_flow_m3s: float,
    cso_quality: dict,
    river_width_m: float,
    river_slope: float,
    fishery_type: str,
) -> dict:
    """
    Run UPM assessment for a single river flow value.
    Returns DO and NH3 profiles, plus FIS assessment on DO timeseries.
    """
    total_flow = river_flow_m3s + cso_flow_m3s
    hydraulics = estimate_river_hydraulics(
        flow_m3s=total_flow, width_m=river_width_m, slope=river_slope
    )

    bod_mix = mixing_concentration(
        river_flow_m3s,
        background_wq["BOD_mg_l"],
        cso_flow_m3s,
        cso_quality["BOD_mg_l"],
    )
    tan_mix = mixing_concentration(
        river_flow_m3s,
        background_wq["TAN_mg_l"],
        cso_flow_m3s,
        cso_quality["TAN_mg_l"],
    )
    do_mix = mixing_concentration(
        river_flow_m3s,
        background_wq["DO_mg_l"],
        cso_flow_m3s,
        cso_quality["DO_mg_l"],
    )

    do_profile = simulate_do_profile(
        do_mix=do_mix,
        bod_mix=bod_mix,
        temperature_c=background_wq["temperature_c"],
        velocity_m_s=hydraulics["velocity_m_s"],
        depth_m=hydraulics["depth_m"],
        distance_m=ASSESSMENT_DISTANCES,
    )
    bod_profile = simulate_bod_decay(
        bod_mix=bod_mix,
        distance_m=ASSESSMENT_DISTANCES,
        velocity_m_s=hydraulics["velocity_m_s"],
    )
    tan_profile = simulate_bod_decay(
        bod_mix=tan_mix,
        distance_m=ASSESSMENT_DISTANCES,
        velocity_m_s=hydraulics["velocity_m_s"],
        k_deoxygenation=0.15,
    )
    nh3_profile = np.array(
        [
            calculate_unionised_ammonia(
                tan_mg_l=value,
                temperature_c=background_wq["temperature_c"],
                pH=background_wq["pH"],
            )
            for value in tan_profile
        ]
    )

    threshold = FISHERY_STANDARDS[fishery_type]["acute"]
    do_timeseries = np.concatenate(
        [
            np.full(2, background_wq["DO_mg_l"]),
            np.repeat(float(np.min(do_profile)), 4),
            np.linspace(float(np.min(do_profile)), background_wq["DO_mg_l"], 6),
            np.full(12, background_wq["DO_mg_l"]),
        ]
    )
    fis = assess_fis(do_timeseries, fishery_type=fishery_type, timestep_hours=1.0)

    return {
        "do_profile": do_profile,
        "bod_profile": bod_profile,
        "nh3_profile": nh3_profile,
        "tan_profile": tan_profile,
        "do_timeseries": do_timeseries,
        "fis_assessment": fis,
        "mixing": {
            "bod_mix": bod_mix,
            "tan_mix": tan_mix,
            "do_mix": do_mix,
            "acute_threshold": threshold,
        },
        "hydraulics": hydraulics,
    }


def build_chart_data(
    do_profile: np.ndarray,
    bod_profile: np.ndarray,
    nh3_profile: np.ndarray,
    do_baseline: np.ndarray,
    mc_do_values: np.ndarray,
    do_standard: float,
    bod_baseline: np.ndarray | None = None,
    nh3_baseline: np.ndarray | None = None,
) -> dict:
    """
    Build chart data ready for JSON serialisation.
    """
    bod_baseline = bod_baseline if bod_baseline is not None else np.zeros_like(bod_profile)
    nh3_baseline = nh3_baseline if nh3_baseline is not None else np.zeros_like(nh3_profile)

    critical_index = int(np.argmin(do_profile))
    below_standard = np.where(do_profile < do_standard)[0]
    recovery_distance = (
        ASSESSMENT_DISTANCES[int(below_standard[-1])] if len(below_standard) else 0
    )
    counts, edges = np.histogram(mc_do_values, bins=10)
    bins = edges[:-1].tolist()

    return {
        "do_profile": {
            "distances_m": ASSESSMENT_DISTANCES.tolist(),
            "do_cso_mg_l": np.round(do_profile, 3).tolist(),
            "do_baseline_mg_l": np.round(do_baseline, 3).tolist(),
            "do_standard_mg_l": float(do_standard),
            "critical_distance_m": float(ASSESSMENT_DISTANCES[critical_index]),
            "recovery_distance_m": float(recovery_distance),
        },
        "bod_profile": {
            "distances_m": ASSESSMENT_DISTANCES.tolist(),
            "bod_cso_mg_l": np.round(bod_profile, 3).tolist(),
            "bod_baseline_mg_l": np.round(bod_baseline, 3).tolist(),
            "bod_standard_mg_l": float(BOD_STANDARD),
        },
        "nh3_profile": {
            "distances_m": ASSESSMENT_DISTANCES.tolist(),
            "nh3_cso_mg_l": np.round(nh3_profile, 4).tolist(),
            "nh3_baseline_mg_l": np.round(nh3_baseline, 4).tolist(),
            "nh3_standard_mg_l": float(NH3_STANDARD),
        },
        "monte_carlo": {
            "bins": [round(float(value), 3) for value in bins],
            "counts": counts.astype(int).tolist(),
            "p10": round(float(np.percentile(mc_do_values, 10)), 3),
            "p50": round(float(np.percentile(mc_do_values, 50)), 3),
            "p90": round(float(np.percentile(mc_do_values, 90)), 3),
            "standard_line": float(do_standard),
        },
    }


def run_monte_carlo(
    background_wq: dict,
    river_flow_stats: dict,
    cso_spills: list[dict],
    cso_quality: dict,
    river_width_m: float = 10.0,
    river_slope: float = 0.001,
    fishery_type: str = "cyprinid",
    n_iterations: int = 1000,
) -> dict:
    """
    Monte Carlo simulation.
    """
    rng = np.random.default_rng(42)
    fit_shape, fit_loc, fit_scale = _fit_lognormal_from_quantiles(river_flow_stats)
    active_spills = _extract_active_spill_flows(cso_spills)
    do_standard = FISHERY_STANDARDS[fishery_type]["stress"]

    baseline_flow = float(river_flow_stats["Q50"])
    baseline_scenario = run_single_scenario(
        river_flow_m3s=baseline_flow,
        background_wq=background_wq,
        cso_flow_m3s=0.0,
        cso_quality=cso_quality,
        river_width_m=river_width_m,
        river_slope=river_slope,
        fishery_type=fishery_type,
    )

    do_min_values = []
    nh3_at_500m = []
    scenario_records = []

    for _ in range(n_iterations):
        river_flow = float(lognorm.rvs(fit_shape, loc=fit_loc, scale=fit_scale, random_state=rng))
        cso_flow = float(rng.choice(active_spills))
        scenario = run_single_scenario(
            river_flow_m3s=river_flow,
            background_wq=background_wq,
            cso_flow_m3s=cso_flow,
            cso_quality=cso_quality,
            river_width_m=river_width_m,
            river_slope=river_slope,
            fishery_type=fishery_type,
        )
        do_min_values.append(float(scenario["do_profile"][3]))
        nh3_at_500m.append(float(scenario["nh3_profile"][3]))
        scenario_records.append(
            {
                "river_flow_m3s": river_flow,
                "cso_flow_m3s": cso_flow,
                "do_profile": scenario["do_profile"],
                "bod_profile": scenario["bod_profile"],
                "nh3_profile": scenario["nh3_profile"],
                "timeseries_min": float(np.min(scenario["do_timeseries"])),
                "timeseries": scenario["do_timeseries"],
            }
        )

    do_min_values_arr = np.array(do_min_values)
    nh3_at_500m_arr = np.array(nh3_at_500m)

    baseline_do_values = np.full(n_iterations, float(baseline_scenario["do_profile"][3]))
    baseline_nh3_values = np.full(n_iterations, float(baseline_scenario["nh3_profile"][3]))

    p99_do = assess_99th_percentile(do_min_values_arr, do_standard, direction="below")
    p99_nh3 = assess_99th_percentile(nh3_at_500m_arr, NH3_STANDARD, direction="above")
    baseline_p99_do = assess_99th_percentile(
        baseline_do_values, do_standard, direction="below"
    )

    baseline_exceedance_pct = round(
        float(np.mean(baseline_do_values < do_standard) * 100.0), 3
    )
    cso_exceedance_pct = round(float(np.mean(do_min_values_arr < do_standard) * 100.0), 3)

    median_record = min(
        scenario_records,
        key=lambda record: abs(record["river_flow_m3s"] - river_flow_stats["Q50"]),
    )
    top_events = sorted(scenario_records, key=lambda record: record["timeseries_min"])[:20]
    combined_top_timeseries = (
        np.concatenate([record["timeseries"] for record in top_events])
        if top_events
        else baseline_scenario["do_timeseries"]
    )

    baseline_fis = assess_fis(
        baseline_scenario["do_timeseries"], fishery_type=fishery_type, timestep_hours=1.0
    )
    cso_fis = assess_fis(combined_top_timeseries, fishery_type=fishery_type, timestep_hours=1.0)
    impact = classify_impact(
        baseline_exceedance_pct=baseline_exceedance_pct,
        cso_exceedance_pct=cso_exceedance_pct,
        baseline_fis=baseline_fis,
        cso_fis=cso_fis,
    )

    chart_data = build_chart_data(
        do_profile=median_record["do_profile"],
        bod_profile=median_record["bod_profile"],
        nh3_profile=median_record["nh3_profile"],
        do_baseline=baseline_scenario["do_profile"],
        mc_do_values=do_min_values_arr,
        do_standard=do_standard,
        bod_baseline=baseline_scenario["bod_profile"],
        nh3_baseline=baseline_scenario["nh3_profile"],
    )

    return {
        "impact_class": impact["impact_class"],
        "summary": impact["summary"],
        "p99_assessment": {"DO": p99_do, "NH3": p99_nh3},
        "fis_assessment": cso_fis,
        "baseline_comparison": {
            "baseline_exceedance_pct": baseline_exceedance_pct,
            "cso_exceedance_pct": cso_exceedance_pct,
            "exceedance_increase_pct": impact["exceedance_increase_pct"],
            "net_impact_class": impact["impact_class"],
            "baseline_p99_do": baseline_p99_do,
        },
        "chart_data": chart_data,
        "model_info": {
            "methodology": "Urban Pollution Management (UPM) v2",
            "regulatory_framework": "Storm Overflow Assessment Framework (SOAF)",
            "monte_carlo_runs": n_iterations,
            "fishery_type": fishery_type.capitalize(),
            "season": "Summer (worst case)",
        },
    }

