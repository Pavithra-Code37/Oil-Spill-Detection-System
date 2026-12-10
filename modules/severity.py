
def analyze_severity(area_hectares):
    """
    Classify potential oil spill candidate based on area.
    This is a preliminary size classification only.
    """

    if area_hectares < 0:
        raise ValueError("Area cannot be negative.")

    if area_hectares < 1:
        level = "Low"
    elif area_hectares < 10:
        level = "Medium"
    else:
        level = "High"

    return {
        "severity": level,
        "area_hectares": round(area_hectares, 4),
        "message": (
            "Potential candidate requires further verification."
        )
    }
