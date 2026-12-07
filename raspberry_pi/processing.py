import cv2
from pathlib import Path


REFERENCE_WIDTH = 2048
REFERENCE_HEIGHT = 1538

X1_REF = 700
Y1_REF = 230
X2_REF = 1100
Y2_REF = 1140


def process_image(image_path):
    image_path = Path(image_path)
    image = cv2.imread(str(image_path))

    if image is None:
        raise RuntimeError(f"Could not load image: {image_path}")

    height, width = image.shape[:2]

    scale_x = width / REFERENCE_WIDTH
    scale_y = height / REFERENCE_HEIGHT

    x1 = int(X1_REF * scale_x)
    y1 = int(Y1_REF * scale_y)
    x2 = int(X2_REF * scale_x)
    y2 = int(Y2_REF * scale_y)

    screw_crop = image[y1:y2, x1:x2]

    if screw_crop.size == 0:
        raise RuntimeError("Crop is empty. Check crop coordinates.")

    output_dir = Path("processed") / image_path.parent.name
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / image_path.name

    if not cv2.imwrite(str(output_path), screw_crop):
        raise RuntimeError(f"Could not save processed image: {output_path}")

    print(f"Processed and saved: {output_path}")
    return output_path
