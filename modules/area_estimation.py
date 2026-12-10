
import numpy as np
import rasterio


def estimate_spill_area(file_path, candidates):
    """
    Estimate candidate-region area from a georeferenced
    Sentinel-1 GeoTIFF image.

    Returns area in square metres and hectares.
    """

    if not file_path.lower().endswith((".tif", ".tiff")):
        raise ValueError(
            "Area estimation requires a georeferenced GeoTIFF image."
        )

    with rasterio.open(file_path) as dataset:
        if dataset.crs is None:
            raise ValueError(
                "Image has no coordinate reference system (CRS)."
            )

        transform = dataset.transform

        # Pixel area based on geospatial transformation
        pixel_area = abs(
            transform.a * transform.e
            - transform.b * transform.d
        )

        if pixel_area <= 0:
            raise ValueError("Invalid pixel dimensions.")

        results = []
        total_pixels = 0

        for candidate in candidates:
            pixels = float(candidate["pixel_area"])

            if pixels < 0:
                continue

            area_sqm = pixels * pixel_area
            area_hectares = area_sqm / 10000

            results.append({
                "candidate": candidate,
                "area_sqm": round(area_sqm, 2),
                "area_hectares": round(area_hectares, 4)
            })

            total_pixels += pixels

        total_area_sqm = total_pixels * pixel_area

    return {
        "regions": results,
        "total_area_sqm": round(total_area_sqm, 2),
        "total_area_hectares": round(
            total_area_sqm / 10000, 4
        ),
        "crs": str(dataset.crs)
    }
