
import cv2
import numpy as np

def detect_oil_spill(image):
    if image is None:
        raise ValueError("No image received.")

    # Convert image to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()

    # Identify unusually dark regions
    threshold_value = np.percentile(gray, 15)
    dark_mask = gray < threshold_value

    # Remove small noisy regions
    mask = dark_mask.astype(np.uint8) * 255
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    # Find candidate regions
    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    candidates = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area >= 20:
            x, y, width, height = cv2.boundingRect(contour)
            candidates.append({
                "x": x,
                "y": y,
                "width": width,
                "height": height,
                "pixel_area": float(area)
            })

    return {
        "mask": mask,
        "candidates": candidates,
        "candidate_count": len(candidates)
    }
