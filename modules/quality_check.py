
import os
from pathlib import Path

import cv2
import rasterio


ALLOWED_EXTENSIONS = {".tif", ".tiff", ".png", ".jpg", ".jpeg"}


def check_image_quality(file_path):

    if not os.path.exists(file_path):
        return False, "Image file not found."

    extension = Path(file_path).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Unsupported image format."

    if os.path.getsize(file_path) == 0:
        return False, "Image file is empty."

    try:
        if extension in {".tif", ".tiff"}:
            with rasterio.open(file_path) as dataset:
                width = dataset.width
                height = dataset.height
                band_count = dataset.count

                if band_count < 1:
                    return False, "No image bands found."

        else:
            image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

            if image is None:
                return False, "Unable to read image."

            height, width = image.shape[:2]

        if width < 64 or height < 64:
            return False, "Image resolution is too small."

        return True, "Image quality check passed."

    except Exception as error:
        return False, f"Image validation failed: {error}"
