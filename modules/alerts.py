
from datetime import datetime


def generate_alert(severity, area_hectares):

    if severity not in ["Low", "Medium", "High"]:
        raise ValueError("Invalid severity level.")

    if area_hectares < 0:
        raise ValueError("Area cannot be negative.")

    alert = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "severity": severity,
        "area_hectares": round(area_hectares, 4),
        "message": (
            f"{severity} priority potential spill candidate detected. "
            "Verification is required."
        )
    }

    return alert
