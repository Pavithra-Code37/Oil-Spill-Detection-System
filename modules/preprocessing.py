
import cv2
import numpy as np
import rasterio


def preprocess_image(file_path):

    if file_path.lower().endswith((".tif", ".tiff")):

        with rasterio.open(file_path) as dataset:
            image = dataset.read(1).astype(np.float32)

            nodata = dataset.nodata
            transform = dataset.transform
            crs = dataset.crs

            if nodata is not None:
                image[image == nodata] = np.nan

    else:
        image = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)

        if image is None:
            raise ValueError("Unable to read the image.")

        image = image.astype(np.float32)
        transform = None
        crs = None

    valid_pixels = np.isfinite(image)

    if not np.any(valid_pixels):
        raise ValueError("Image contains no valid pixel values.")

    low, high = np.percentile(
        image[valid_pixels], [2, 98]
    )

    if high <= low:
        raise ValueError("Image has insufficient intensity variation.")

    processed = np.zeros(image.shape, dtype=np.uint8)

    scaled = (image[valid_pixels] - low) / (high - low)
    scaled = np.clip(scaled, 0, 1) * 255

    processed[valid_pixels] = scaled.astype(np.uint8)

    return {
        "image": processed,
        "transform": transform,
        "crs": crs,
        "width": processed.shape[1],
        "height": processed.shape[0]
    }
