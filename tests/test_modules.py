
import os
import tempfile
import numpy as np

from modules.image_upload import save_uploaded_image
from modules.quality_check import check_image_quality
from modules.preprocessing import preprocess_image
from modules.mapping import create_spill_map
from modules.reports import generate_report
from modules.history import save_analysis, get_history


class FakeUploadedFile:
    name = "sample.png"

    def __init__(self, data):
        self.data = data

    def getbuffer(self):
        return self.data


def test_image_upload():
    with tempfile.TemporaryDirectory() as folder:
        fake_image = FakeUploadedFile(b"sample image data")

        path = save_uploaded_image(fake_image, folder)

        assert os.path.exists(path)
        assert path.endswith(".png")


def test_quality_check():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "test.png")

        import cv2
        image = np.full((100, 100), 150, dtype=np.uint8)
        cv2.imwrite(path, image)

        valid, message = check_image_quality(path)

        assert valid is True


def test_preprocessing():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "test.png")

        import cv2
        image = np.random.randint(
            20, 220, (100, 100), dtype=np.uint8
        )
        cv2.imwrite(path, image)

        result = preprocess_image(path)

        assert "image" in result
        assert result["image"].dtype == np.uint8


def test_mapping():
    map_object = create_spill_map(
        13.0827, 80.2707, "Low"
    )

    assert map_object is not None


def test_pdf_report():
    with tempfile.TemporaryDirectory() as folder:
        path = generate_report(
            {
                "Candidate Count": 2,
                "Priority": "Low"
            },
            folder
        )

        assert os.path.exists(path)
        assert path.endswith(".pdf")


def test_history():
    with tempfile.TemporaryDirectory() as folder:
        original_directory = os.getcwd()

        try:
            os.chdir(folder)

            save_analysis(
                "test.png", 2, 100, 100, "Low"
            )

            records = get_history()

            assert len(records) == 1
            assert records[0][2] == "test.png"

        finally:
            os.chdir(original_directory)
