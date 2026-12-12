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
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)

    # Detect dark regions using a more selective threshold
    threshold_value = np.percentile(blurred, 10)

    mask = np.zeros_like(blurred, dtype=np.uint8)
    mask[blurred < threshold_value] = 255

    # Remove small isolated regions
    kernel = np.ones((5, 5), np.uint8)

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    # Join nearby dark pixels
    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    candidates = []

    image_area = gray.shape[0] * gray.shape[1]
    minimum_area = max(150, image_area * 0.0001)
    maximum_area = image_area * 0.20

    for contour in contours:

        pixel_area = cv2.contourArea(contour)

        if pixel_area < minimum_area:
            continue

        if pixel_area > maximum_area:
            continue

        x, y, width, height = cv2.boundingRect(contour)

        # Ignore extremely thin regions
        if width < 8 or height < 8:
            continue

        aspect_ratio = width / float(height)

        if aspect_ratio > 12 or aspect_ratio < 0.08:
            continue

        candidates.append({
            "x": int(x),
            "y": int(y),
            "width": int(width),
            "height": int(height),
            "pixel_area": float(pixel_area),
            "aspect_ratio": float(aspect_ratio)
        })

    return {
        "mask": mask,
        "candidates": candidates,
        "candidate_count": len(candidates),
        "threshold_value": float(threshold_value),
        "method": "Selective dark-region candidate screening",
        "note": (
            "Potential dark regions only. "
            "This method does not confirm oil spills."
        )
    }