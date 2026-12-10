
def analyze_severity(candidates, image_shape):
    image_height, image_width = image_shape[:2]

    total_pixels = image_height * image_width

    if total_pixels <= 0:
        raise ValueError("Invalid image dimensions.")

    candidate_pixels = sum(
        candidate["pixel_area"]
        for candidate in candidates
    )

    coverage_percentage = (
        candidate_pixels / total_pixels
    ) * 100

    if coverage_percentage < 1:
        priority = "Low"
    elif coverage_percentage < 5:
        priority = "Medium"
    else:
        priority = "High"

    return {
        "priority": priority,
        "candidate_pixel_area": round(candidate_pixels, 2),
        "coverage_percentage": round(coverage_percentage, 2),
        "message": (
            "Preliminary screening priority based on candidate "
            "pixel coverage. Not a confirmed environmental severity."
        )
    }
