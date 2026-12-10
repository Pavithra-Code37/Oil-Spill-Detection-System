
import os
from pathlib import Path


ALLOWED_EXTENSIONS = {".tif", ".tiff", ".png", ".jpg", ".jpeg"}


def save_uploaded_image(uploaded_file, upload_dir="uploads"):

    if uploaded_file is None:
        raise ValueError("Please upload an image.")

    filename = Path(uploaded_file.name).name
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported image format.")

    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as file:
        file.write(uploaded_file.getbuffer())

    return file_path
