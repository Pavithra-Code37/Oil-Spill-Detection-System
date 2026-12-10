
def review_candidates(candidates, image_shape):
    """
    Screen detected dark regions and flag suspicious candidates
    for manual review. This does not confirm an oil spill.
    """

    image_height, image_width = image_shape[:2]
    image_area = image_height * image_width

    reviewed = []

    for candidate in candidates:
        x = candidate["x"]
        y = candidate["y"]
        width = candidate["width"]
        height = candidate["height"]
        pixel_area = candidate["pixel_area"]

        reasons = []

        # Check whether the region touches the image boundary
        if (
            x <= 0 or y <= 0
            or x + width >= image_width
            or y + height >= image_height
        ):
            reasons.append("Region touches image boundary")

        # Flag unusually large regions
        if pixel_area > image_area * 0.25:
            reasons.append("Region is unusually large")

        reviewed.append({
            **candidate,
            "review_status": (
                "Needs Review" if reasons else "Candidate"
            ),
            "review_reasons": reasons
        })

    return reviewed
