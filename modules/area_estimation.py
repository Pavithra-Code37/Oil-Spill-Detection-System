
import numpy as np


def estimate_area(mask):
    if mask is None:
        raise ValueError("No detection mask received.")

    if len(mask.shape) == 3:
        raise ValueError("Expected a single-channel detection mask.")

    total_pixels = mask.shape[0] * mask.shape[1]

    if total_pixels == 0:
        raise ValueError("Invalid image dimensions.")

    candidate_pixels = int(np.count_nonzero(mask))

    coverage_percentage = (
        candidate_pixels / total_pixels
    ) * 100

    return {
        "candidate_pixel_area": candidate_pixels,
        "total_image_pixels": total_pixels,
        "coverage_percentage": round(coverage_percentage, 2),
        "area_unit": "pixels",
        "note": (
            "Pixel-based estimate only. "
            "Geographic area in square metres or hectares "
            "cannot be determined from an ordinary PNG/JPG image."
        )
    }
