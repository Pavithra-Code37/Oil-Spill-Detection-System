
import cv2
import numpy as np

def preprocess_image(file_path):

    image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

    if image is None:
        raise ValueError("Unable to read the image.")

    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    image = image.astype(np.float32)

    valid_pixels = np.isfinite(image)

    if not np.any(valid_pixels):
        raise ValueError("Image contains no valid pixels.")

    low, high = np.percentile(
        image[valid_pixels], [2, 98]
    )

    if high <= low:
        raise ValueError("Insufficient image intensity variation.")

    processed = np.zeros(image.shape, dtype=np.uint8)

    scaled = (image[valid_pixels] - low) / (high - low)
    scaled = np.clip(scaled, 0, 1) * 255

    processed[valid_pixels] = scaled.astype(np.uint8)

    return {
        "image": processed,
        "transform": None,
        "crs": None,
        "width": processed.shape[1],
        "height": processed.shape[0]
    }
