
import cv2
import time
from pathlib import Path


def capture_four_images():

    output_dir = Path("captures")
    output_dir.mkdir(exist_ok=True)

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        raise RuntimeError("Could not open camera.")

    # Let camera initialize
    for _ in range(10):
        cap.read()

    image_paths = []

    for i in range(4):

        ret, frame = cap.read()

        if not ret:
            cap.release()
            raise RuntimeError("Failed to capture image.")

        image_path = output_dir / f"screw_{i + 1}.jpg"

        cv2.imwrite(str(image_path), frame)
        image_paths.append(image_path)

        print(f"Captured image {i + 1}/4")

        time.sleep(0.5)

    cap.release()

    return image_paths
