
from pathlib import Path

import cv2
import numpy as np


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}


def extract_features(image_path):
    image = cv2.imread(str(image_path))

    if image is None:
        return None

    image = cv2.resize(image, (128, 128))

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    hsv_hist = cv2.calcHist(
        [hsv], [0, 1, 2], None,
        [8, 8, 8],
        [0, 180, 0, 256, 0, 256]
    )

    cv2.normalize(hsv_hist, hsv_hist)

    gray_hist = cv2.calcHist(
        [gray], [0], None, [32], [0, 256]
    )

    cv2.normalize(gray_hist, gray_hist)

    return (
        hsv_hist.flatten().astype(np.float32),
        gray_hist.flatten().astype(np.float32)
    )


def compare_features(first, second):
    hsv_distance = cv2.compareHist(
        first[0],
        second[0],
        cv2.HISTCMP_BHATTACHARYYA
    )

    gray_distance = cv2.compareHist(
        first[1],
        second[1],
        cv2.HISTCMP_BHATTACHARYYA
    )

    return (0.7 * hsv_distance) + (0.3 * gray_distance)


def classify_image(image_path):

    uploaded_features = extract_features(image_path)

    if uploaded_features is None:
        return {
            "status": "UNCERTAIN",
            "confidence": 0,
            "message": "Unable to read uploaded image."
        }

    dataset = {
        "OIL": DATASET_DIR / "oil_spill",
        "NO OIL": DATASET_DIR / "no_oil",
        "LOOK-ALIKE": DATASET_DIR / "look_alikes"
    }

    matches = []

    for label, folder in dataset.items():

        if not folder.exists():
            continue

        for file in folder.iterdir():

            if file.suffix.lower() not in IMAGE_EXTENSIONS:
                continue

            reference_features = extract_features(file)

            if reference_features is None:
                continue

            distance = compare_features(
                uploaded_features,
                reference_features
            )

            matches.append({
                "label": label,
                "distance": distance,
                "filename": file.name
            })

    if not matches:
        return {
            "status": "UNCERTAIN",
            "confidence": 0,
            "message": "No valid reference images found in dataset."
        }

    matches.sort(key=lambda item: item["distance"])

    nearest = matches[0]

    confidence = max(
        0,
        min(100, (1 - nearest["distance"]) * 100)
    )

    # Require a close visual match before assigning a class.
    if nearest["distance"] > 0.35:

        return {
            "status": "UNCERTAIN",
            "confidence": round(confidence, 2),
            "reference_class": nearest["label"],
            "reference_file": nearest["filename"],
            "message": "No sufficiently close dataset match. Manual verification required."
        }

    return {
        "status": nearest["label"],
        "confidence": round(confidence, 2),
        "reference_class": nearest["label"],
        "reference_file": nearest["filename"],
        "message": "Nearest dataset-image similarity result. Not a validated oil-spill prediction."
    }
