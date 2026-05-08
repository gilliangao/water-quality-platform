import numpy as np


def do_saturation(temperature_c: float) -> float:
    """DO saturation (mg/L). Formula: 468 / (31.6 + T)"""
    return 468.0 / (31.6 + temperature_c)


def estimate_river_hydraulics(
    flow_m3s: float, width_m: float = 10.0, slope: float = 0.001
) -> dict:
    """
    Manning's equation (n=0.035 for natural channel):
    A = width * depth, R ≈ depth (wide channel), Q = A * (R^(2/3) * S^0.5) / n
    Solve for depth given Q. Returns {"velocity_m_s": float, "depth_m": float}
    """
    n = 0.035
    depth_m = ((flow_m3s * n) / (width_m * np.sqrt(slope))) ** (3.0 / 5.0)
    area_m2 = width_m * depth_m
    velocity_m_s = flow_m3s / area_m2 if area_m2 > 0 else 0.0
    return {"velocity_m_s": float(velocity_m_s), "depth_m": float(depth_m)}


def mixing_concentration(
    q_river: float, c_river: float, q_cso: float, c_cso: float
) -> float:
    """
    Mass balance at CSO discharge point.
    C_mix = (Q_river * C_river + Q_cso * C_cso) / (Q_river + Q_cso)
    """
    total_flow = q_river + q_cso
    if total_flow <= 0:
        raise ValueError("Total flow must be greater than zero")
    return ((q_river * c_river) + (q_cso * c_cso)) / total_flow


def simulate_bod_decay(
    bod_mix: float,
    distance_m: np.ndarray,
    velocity_m_s: float,
    k_deoxygenation: float = 0.3,
) -> np.ndarray:
    """
    BOD(x) = BOD_mix * exp(-k_d * x / (U * 86400))
    k_d in /day, U in m/s, x in m. Returns mg/L at each distance.
    """
    if velocity_m_s <= 0:
        raise ValueError("Velocity must be greater than zero")
    travel_time_days = distance_m / (velocity_m_s * 86400.0)
    return bod_mix * np.exp(-k_deoxygenation * travel_time_days)


def calculate_unionised_ammonia(
    tan_mg_l: float, temperature_c: float, pH: float
) -> float:
    """
    pKa = 0.09018 + 2729.92 / (temperature_c + 273.15)
    NH3 = TAN / (1 + 10^(pKa - pH))
    Returns un-ionised NH3 in mg/L.
    """
    pka = 0.09018 + 2729.92 / (temperature_c + 273.15)
    return tan_mg_l / (1.0 + 10 ** (pka - pH))


def simulate_do_profile(
    do_mix: float,
    bod_mix: float,
    temperature_c: float,
    velocity_m_s: float,
    depth_m: float,
    distance_m: np.ndarray,
    k_deoxygenation: float = 0.3,
    k_reaeration: float | None = None,
) -> np.ndarray:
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
    if velocity_m_s <= 0 or depth_m <= 0:
        raise ValueError("Velocity and depth must be greater than zero")

    do_sat = do_saturation(temperature_c)
    d0 = do_sat - do_mix
    travel_time_days = distance_m / (velocity_m_s * 86400.0)

    if k_reaeration is None:
        k_reaeration = 3.93 * np.sqrt(velocity_m_s) / (depth_m**1.5)

    if np.isclose(k_reaeration, k_deoxygenation):
        k_reaeration += 1e-6

    oxygen_deficit = (
        d0 * np.exp(-k_reaeration * travel_time_days)
        + (
            (k_deoxygenation * bod_mix)
            / (k_reaeration - k_deoxygenation)
            * (
                np.exp(-k_deoxygenation * travel_time_days)
                - np.exp(-k_reaeration * travel_time_days)
            )
        )
    )
    do_profile = do_sat - oxygen_deficit
    return np.clip(do_profile, 0.0, do_sat)

