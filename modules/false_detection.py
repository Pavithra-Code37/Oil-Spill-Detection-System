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
        if pixel_area > image_area * 0.20:
            reasons.append("Region is unusually large")

        # Check unusually small regions
        if pixel_area < 150:
            reasons.append("Region is too small")

        # Check elongated shape
        if width > 0 and height > 0:
            aspect_ratio = max(width, height) / min(width, height)

            if aspect_ratio > 8:
                reasons.append("Region has an elongated shape")

        # Check image dimensions
        if width < 8 or height < 8:
            reasons.append("Region dimensions are too small")

        reviewed.append({
            **candidate,
            "review_status": (
                "Needs Review" if reasons else "Candidate"
            ),
            "review_reasons": reasons
        })

    return reviewed