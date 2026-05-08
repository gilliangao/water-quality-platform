DEMO_RESPONSE = {
    "impact_class": "Moderate",
    "summary": "CSO discharge increases dissolved oxygen exceedance frequency by 1.2%, with 3 acute stress events per year. FIS standard marginally not met. Investment in storage or treatment is recommended.",
    "p99_assessment": {
        "DO": {"p99_value": 6.8, "standard": 6.0, "exceedance": False, "margin": 0.8},
        "NH3": {"p99_value": 0.019, "standard": 0.025, "exceedance": False, "margin": 0.006},
    },
    "fis_assessment": {
        "events_detected": 14,
        "events_per_year": 3.1,
        "mean_duration_hours": 5.2,
        "max_duration_hours": 11.4,
        "max_severity_mg_l": 1.8,
        "fis_standard_met": False,
        "fishery_type": "cyprinid",
        "thresholds": {"stress": 5.0, "acute": 4.0},
    },
    "baseline_comparison": {
        "baseline_exceedance_pct": 0.4,
        "cso_exceedance_pct": 1.6,
        "exceedance_increase_pct": 1.2,
        "net_impact_class": "Moderate",
    },
    "chart_data": {
        "do_profile": {
            "distances_m": [0, 100, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000],
            "do_baseline_mg_l": [9.4, 9.4, 9.3, 9.3, 9.3, 9.3, 9.4, 9.4, 9.4, 9.4, 9.4],
            "do_cso_mg_l": [7.1, 6.2, 5.6, 5.4, 5.5, 5.8, 6.4, 7.0, 7.9, 8.6, 9.1],
            "do_standard_mg_l": 6.0,
            "critical_distance_m": 500,
            "recovery_distance_m": 3800,
        },
        "bod_profile": {
            "distances_m": [0, 100, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000],
            "bod_baseline_mg_l": [3.1, 3.0, 2.9, 2.8, 2.7, 2.6, 2.5, 2.4, 2.2, 2.1, 2.0],
            "bod_cso_mg_l": [18.4, 14.2, 10.1, 7.2, 5.5, 4.4, 3.2, 2.7, 2.2, 2.0, 1.9],
            "bod_standard_mg_l": 5.0,
        },
        "nh3_profile": {
            "distances_m": [0, 100, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 5000],
            "nh3_baseline_mg_l": [0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004],
            "nh3_cso_mg_l": [0.021, 0.019, 0.017, 0.015, 0.013, 0.012, 0.010, 0.009, 0.007, 0.006, 0.005],
            "nh3_standard_mg_l": 0.025,
        },
        "monte_carlo": {
            "bins": [4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0],
            "counts": [12, 28, 67, 143, 218, 241, 172, 84, 27, 8],
            "p10": 5.8,
            "p50": 7.1,
            "p90": 8.3,
            "standard_line": 6.0,
        },
    },
    "model_info": {
        "methodology": "Urban Pollution Management (UPM) v2",
        "regulatory_framework": "Storm Overflow Assessment Framework (SOAF)",
        "monte_carlo_runs": 1000,
        "fishery_type": "Cyprinid",
        "season": "Summer (worst case)",
    },
}

