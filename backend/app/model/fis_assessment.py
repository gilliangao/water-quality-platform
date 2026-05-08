import numpy as np
import pandas as pd

FISHERY_STANDARDS = {
    "salmonid": {"stress": 6.0, "acute": 5.0},
    "cyprinid": {"stress": 5.0, "acute": 4.0},
}


def assess_99th_percentile(
    values: np.ndarray, standard: float, direction: str = "below"
) -> dict:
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
    p99_value = float(np.percentile(values, 99))
    if direction == "below":
        exceedance = p99_value < standard
        margin = p99_value - standard
    elif direction == "above":
        exceedance = p99_value > standard
        margin = standard - p99_value
    else:
        raise ValueError("direction must be 'below' or 'above'")

    return {
        "p99_value": round(p99_value, 3),
        "standard": float(standard),
        "exceedance": bool(exceedance),
        "margin": round(float(margin), 3),
    }


def detect_stress_events(
    do_series: np.ndarray, threshold: float, timestep_hours: float = 1.0
) -> list[dict]:
    """
    Find contiguous periods where DO < threshold.
    Returns list of events: [{"duration_hours": float, "min_do": float,
                               "severity_mg_l": float}, ...]
    severity = threshold - min_do (how far below threshold)
    """
    series = pd.Series(do_series < threshold)
    events: list[dict] = []
    start_idx: int | None = None

    for idx, is_below in enumerate(series):
        if is_below and start_idx is None:
            start_idx = idx
        elif not is_below and start_idx is not None:
            segment = do_series[start_idx:idx]
            min_do = float(np.min(segment))
            events.append(
                {
                    "duration_hours": round((idx - start_idx) * timestep_hours, 3),
                    "min_do": round(min_do, 3),
                    "severity_mg_l": round(threshold - min_do, 3),
                }
            )
            start_idx = None

    if start_idx is not None:
        segment = do_series[start_idx:]
        min_do = float(np.min(segment))
        events.append(
            {
                "duration_hours": round((len(do_series) - start_idx) * timestep_hours, 3),
                "min_do": round(min_do, 3),
                "severity_mg_l": round(threshold - min_do, 3),
            }
        )

    return events


def assess_fis(
    do_series: np.ndarray,
    fishery_type: str = "cyprinid",
    timestep_hours: float = 1.0,
    n_years: float = 1.0,
) -> dict:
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
    thresholds = FISHERY_STANDARDS[fishery_type]
    events = detect_stress_events(do_series, thresholds["acute"], timestep_hours)
    durations = [event["duration_hours"] for event in events]
    severities = [event["severity_mg_l"] for event in events]
    events_per_year = len(events) / n_years if n_years > 0 else float(len(events))
    mean_duration = float(np.mean(durations)) if durations else 0.0
    max_duration = float(np.max(durations)) if durations else 0.0
    max_severity = float(np.max(severities)) if severities else 0.0
    standard_met = (
        events_per_year <= 3
        and mean_duration <= 6
        and max_duration <= 24
    )

    return {
        "events_detected": len(events),
        "events_per_year": round(events_per_year, 3),
        "mean_duration_hours": round(mean_duration, 3),
        "max_duration_hours": round(max_duration, 3),
        "max_severity_mg_l": round(max_severity, 3),
        "fis_standard_met": bool(standard_met),
        "fishery_type": fishery_type,
        "thresholds": thresholds,
    }

