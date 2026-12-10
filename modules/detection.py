
import cv2
import numpy as np


def detect_oil_spill(image):
    if image is None:
        raise ValueError("No image received.")

    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()

    if gray.dtype != np.uint8:
        gray = cv2.normalize(
            gray, None, 0, 255, cv2.NORM_MINMAX
        ).astype(np.uint8)

    # Reduce image noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Identify unusually dark regions for preliminary screening
    threshold_value = np.percentile(blurred, 15)
    mask = np.zeros_like(blurred, dtype=np.uint8)
    mask[blurred < threshold_value] = 255

    # Remove small isolated noise
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(
        mask, cv2.MORPH_OPEN, kernel
    )

    # Find candidate regions
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    candidates = []

    for contour in contours:
        pixel_area = cv2.contourArea(contour)

        if pixel_area >= 20:
            x, y, width, height = cv2.boundingRect(contour)

            candidates.append({
                "x": int(x),
                "y": int(y),
                "width": int(width),
                "height": int(height),
                "pixel_area": float(pixel_area)
            })

    return {
        "mask": mask,
        "candidates": candidates,
        "candidate_count": len(candidates),
        "threshold_value": float(threshold_value),
        "method": "Dark-region threshold screening",
        "note": "Potential candidates only; not confirmed oil spills."
    }
