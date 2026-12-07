from detection import ScrewDetector
from camera import capture_four_images
from processing import process_image
from model import inspect_images
from communication import MachineCommunication


def main():
    detector = None
    machine = None

    try:
        # Open the camera once and keep using the same live stream.
        detector = ScrewDetector(camera_index=0)

        # Connect to the ESP32 and start the conveyor exactly once.
        machine = MachineCommunication(port="/dev/ttyACM0", baudrate=115200)
        machine.start_conveyor()

        screw_number = 0
        print("\nSystem running. Press Q in the camera window to exit.")

        while True:
            # Conveyor remains running while the camera watches the belt.
            if not detector.wait_for_screw():
                break

            screw_number += 1
            print(f"\n===== SCREW {screw_number} DETECTED =====")

            # Capture from the SAME camera stream used for detection.
            image_paths = capture_four_images(
                detector.cap,
                screw_number=screw_number
            )

            processed_images = [
                process_image(image_path)
                for image_path in image_paths
            ]

            print("\nRunning anomaly inspection...")
            result = inspect_images(processed_images)

            command = "BAD" if result["is_anomalous"] else "GOOD"
            print(f"\nFINAL CLASSIFICATION: {command}")

            # Send one sorting command and wait until the ESP32 says READY.
            machine.sort_and_wait(command)

            # Do not trigger again on the same screw. Wait for the ROI to
            # become empty before looking for the next screw.
            print("Sorter ready. Waiting for inspection area to clear...")
            detector.wait_until_clear()

    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

    finally:
        # Intentionally do NOT send STOP: the conveyor is designed to run
        # continuously. The user stops the machine using its physical power
        # control.
        if detector is not None:
            detector.close()
        if machine is not None:
            machine.close()

        print("Pi program closed.")


if __name__ == "__main__":
    main()
