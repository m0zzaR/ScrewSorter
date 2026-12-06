
from detection import wait_for_screw
from camera import capture_four_images
from processing import process_image
from model import inspect_images


def main():

    while True:

        # Wait for screw
        detected = wait_for_screw()

        if not detected:
            break

        print("\nScrew detected!")

        # Capture four images
        image_paths = capture_four_images()

        # Process all four images
        processed_images = []

        for image_path in image_paths:
            processed_path = process_image(image_path)
            processed_images.append(processed_path)

        print("\nRunning PatchCore...")

        # Inspect all four images
        result = inspect_images(processed_images)

        # Final classification
        if result["is_anomalous"]:
            print("SCREW IS DEFECTIVE")
            # TODO: Send BAD to ESP32
        else:
            print("SCREW IS GOOD")
            # TODO: Send GOOD to ESP32

        print("\nWaiting for next screw...")


if __name__ == "__main__":
    main()
