
import time

from detection import ScrewDetector
from camera import capture_four_images
from processing import process_image
from model import inspect_images
from communication import MachineCommunication


def main():
    detector = None
    machine = None
    screw_number = 0

    try:
        print("Starting screw inspection system...")

        detector = ScrewDetector()

        machine = MachineCommunication(
            port="/dev/ttyACM0",
            baudrate=115200
        )

        # Start conveyor once. It runs continuously.
        print("Starting conveyor...")
        machine.start_conveyor()

        while True:
            # 1. Detect screw
            detected = detector.wait_for_screw()

            if not detected:
                break

            screw_number += 1
            print(f"\nInspecting screw #{screw_number}")

            # 2. Capture four images
            image_paths = capture_four_images(
                detector,
                screw_number=screw_number
            )

            # 3. Process each image
            processed_images = [
                process_image(path) for path in image_paths
            ]

            # 4. Run anomaly detection
            result = inspect_images(processed_images)

            # 5. Determine sorting category
            if result["is_anomalous"]:
                command = "BAD"
                print("DEFECTIVE SCREW")
            else:
                command = "GOOD"
                print("GOOD SCREW")

            # 6. Sort screw and wait for ESP32 READY
            machine.sort_and_wait(command)

            # 7. Wait until screw leaves inspection area
            detector.wait_until_clear()

            print(f"Screw #{screw_number} complete.")
            print("Waiting for next screw...\n")

    except KeyboardInterrupt:
        print("\nProgram stopped by user.")

    except Exception as error:
        print(f"\nERROR: {error}")

    finally:
        print("Shutting down system...")

        # Stop conveyor even if another cleanup step fails.
        if machine is not None:
            try:
                machine.send_command("STOP")
                time.sleep(0.2)
            except Exception as error:
                print(f"Could not stop motor: {error}")
            finally:
                machine.close()

        if detector is not None:
            detector.close()

        print("System shut down.")


if __name__ == "__main__":
    main()
