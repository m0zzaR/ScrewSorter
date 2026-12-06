
import cv2
from pathlib import Path

# Reference resolution
REFERENCE_WIDTH = 2048
REFERENCE_HEIGHT = 1538

# Crop coordinates
X1_REF = 700
Y1_REF = 230
X2_REF = 1100
Y2_REF = 1140


def process_image(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        raise Exception(f"Could not load image: {image_path}")

    height, width = image.shape[:2]

    # Scale crop coordinates to actual image resolution
    scale_x = width / REFERENCE_WIDTH
    scale_y = height / REFERENCE_HEIGHT

    x1 = int(X1_REF * scale_x)
    y1 = int(Y1_REF * scale_y)
    x2 = int(X2_REF * scale_x)
    y2 = int(Y2_REF * scale_y)

    # Crop screw
    screw_crop = image[y1:y2, x1:x2]

    if screw_crop.size == 0:
        raise Exception("Crop is empty. Check crop coordinates.")

    # Create processed folder
    output_dir = Path("processed")
    output_dir.mkdir(exist_ok=True)

    # Save processed crop
    output_path = output_dir / Path(image_path).name

    cv2.imwrite(str(output_path), screw_crop)

    print(f"Processed: {image_path}")
    print(f"Saved: {output_path}")

    return output_path
