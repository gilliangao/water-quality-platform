def classify_impact(
    baseline_exceedance_pct: float,
    cso_exceedance_pct: float,
    baseline_fis: dict,
    cso_fis: dict,
) -> dict:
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
    increase_pct = max(0.0, cso_exceedance_pct - baseline_exceedance_pct)

    if cso_fis["fis_standard_met"] and baseline_fis["fis_standard_met"]:
        fis_impact = "Worsened" if cso_fis["events_per_year"] > baseline_fis["events_per_year"] else "No change"
    elif baseline_fis["fis_standard_met"] and not cso_fis["fis_standard_met"]:
        fis_impact = "Standard breached"
    else:
        fis_impact = "Worsened" if cso_fis["events_per_year"] > baseline_fis["events_per_year"] else "No change"

    severe_fis = baseline_fis["events_per_year"] == 0 and cso_fis["events_per_year"] > 3
    if not severe_fis and baseline_fis["events_per_year"] > 0:
        severe_fis = cso_fis["events_per_year"] > (baseline_fis["events_per_year"] * 3)

    if increase_pct > 5.0 or severe_fis:
        impact_class = "Severe"
    elif increase_pct >= 2.0 or (
        baseline_fis["fis_standard_met"] and not cso_fis["fis_standard_met"]
    ):
        impact_class = "Significant"
    elif increase_pct >= 0.5 or (
        cso_fis["events_per_year"] > baseline_fis["events_per_year"]
        and cso_fis["fis_standard_met"]
    ):
        impact_class = "Moderate"
    else:
        impact_class = "Low"

    summary = (
        f"CSO discharge increases dissolved oxygen exceedance frequency by "
        f"{increase_pct:.1f}%, with {cso_fis['events_per_year']:.1f} acute stress "
        f"events per year. FIS status: {fis_impact.lower()}."
    )

    return {
        "impact_class": impact_class,
        "exceedance_increase_pct": round(increase_pct, 3),
        "fis_impact": fis_impact,
        "summary": summary,
    }

