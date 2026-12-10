
import os
from pathlib import Path
import cv2

ALLOWED_EXTENSIONS = {".tif", ".tiff", ".png", ".jpg", ".jpeg"}

def check_image_quality(file_path):

    if not os.path.exists(file_path):
        return False, "Image file not found."

    extension = Path(file_path).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Unsupported image format."

    if os.path.getsize(file_path) == 0:
        return False, "Image file is empty."

    image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

    if image is None:
        return False, "Unable to read image."

    height, width = image.shape[:2]

    if width < 64 or height < 64:
        return False, "Image resolution is too small."

    return True, "Image quality check passed."
