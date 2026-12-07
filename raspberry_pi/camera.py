import cv2
from pathlib import Path
from datetime import datetime
import time


def capture_four_images(cap, screw_number):
    """
    Capture four images from the already-open camera stream.
    Reusing the detection camera avoids closing/reopening the camera.
    """
    output_dir = Path("captures") / (
        f"screw_{screw_number:04d}_{datetime.now():%Y%m%d_%H%M%S}"
    )
    output_dir.mkdir(parents=True, exist_ok=False)

    image_paths = []

    # Discard a couple of frames so the first saved frame is fresh.
    for _ in range(2):
        cap.read()

    for i in range(4):
        ret, frame = cap.read()

        if not ret:
            raise RuntimeError(f"Failed to capture image {i + 1}/4.")

        image_path = output_dir / f"image_{i + 1}.jpg"

        if not cv2.imwrite(str(image_path), frame):
            raise RuntimeError(f"Could not save image: {image_path}")

        image_paths.append(image_path)
        print(f"Captured image {i + 1}/4: {image_path}")

        if i < 3:
            time.sleep(0.25)

    return image_paths
