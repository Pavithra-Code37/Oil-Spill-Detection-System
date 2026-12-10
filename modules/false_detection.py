
def review_candidates(candidates, image_shape):
    image_height, image_width = image_shape[:2]
    image_area = image_height * image_width

    if image_area <= 0:
        raise ValueError("Invalid image dimensions.")

    reviewed = []

    for candidate in candidates:
        x = candidate["x"]
        y = candidate["y"]
        width = candidate["width"]
        height = candidate["height"]
        pixel_area = candidate["pixel_area"]

        reasons = []

        # Check image boundary
        if (
            x <= 0 or y <= 0
            or x + width >= image_width
            or y + height >= image_height
        ):
            reasons.append("Region touches image boundary")

        # Check unusually large regions
        if pixel_area > image_area * 0.25:
            reasons.append("Region is unusually large")

        # Check extremely narrow regions
        if min(width, height) > 0:
            aspect_ratio = max(width, height) / min(width, height)

            if aspect_ratio > 10:
                reasons.append("Region has an unusual elongated shape")

        reviewed.append({
            **candidate,
            "review_status": (
                "Needs Review" if reasons else "Candidate"
            ),
            "review_reasons": reasons
        })

    return reviewed
