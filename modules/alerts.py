
from datetime import datetime


def generate_alert(severity, area_percentage, candidate_count):

    if severity not in ["Low", "Medium", "High"]:
        raise ValueError("Invalid screening priority.")

    if not 0 <= area_percentage <= 100:
        raise ValueError("Invalid candidate coverage percentage.")

    if candidate_count < 0:
        raise ValueError("Candidate count cannot be negative.")

    if severity == "High":
        priority_message = "High Priority - Immediate review recommended."

    elif severity == "Medium":
        priority_message = "Medium Priority - Further review recommended."

    else:
        priority_message = "Low Priority - Routine review recommended."

    alert = {
        "alert_id": datetime.now().strftime("%Y%m%d%H%M%S"),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "screening_priority": severity,
        "candidate_count": candidate_count,
        "candidate_coverage_percentage": round(area_percentage, 2),
        "message": priority_message,
        "verification_status": "Pending Verification",
        "note": "Potential candidate only. Not a confirmed oil spill."
    }

    return alert
