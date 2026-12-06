
import cv2
import numpy as np
import time

# Camera settings
CAMERA_INDEX = 0
REFERENCE_WIDTH = 2048
REFERENCE_HEIGHT = 1538

# Inspection region (reference coordinates)
X1_REF = 800
Y1_REF = 230
X2_REF = 1000
Y2_REF = 1140

# Detection settings
BACKGROUND_FRAMES = 30
PIXEL_THRESHOLD = 25
CHANGE_THRESHOLD = 0.03       # 3% of ROI pixels must change
CONSECUTIVE_FRAMES = 5

# Optional debug video recording
RECORD_VIDEO = False
VIDEO_FILENAME = "detection_debug.avi"


def wait_for_screw():

    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        raise RuntimeError("Could not open camera.")

    # Get actual camera resolution
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"Camera resolution: {width} x {height}")

    # Scale inspection region
    scale_x = width / REFERENCE_WIDTH
    scale_y = height / REFERENCE_HEIGHT

    x1 = int(X1_REF * scale_x)
    y1 = int(Y1_REF * scale_y)
    x2 = int(X2_REF * scale_x)
    y2 = int(Y2_REF * scale_y)

    print(f"Watching inspection region: ({x1}, {y1}) to ({x2}, {y2})")

    # Optional video recording
    writer = None

    if RECORD_VIDEO:
        fourcc = cv2.VideoWriter_fourcc(*"XVID")
        writer = cv2.VideoWriter(
            VIDEO_FILENAME,
            fourcc,
            20.0,
            (width, height)
        )

    # Build background reference
    print("Building background reference. Keep inspection region empty...")

    background_samples = []

    for i in range(BACKGROUND_FRAMES):
        ret, frame = cap.read()

        if not ret:
            cap.release()
            raise RuntimeError("Could not read camera frame.")

        roi = frame[y1:y2, x1:x2]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)

        background_samples.append(gray)

        if writer is not None:
            writer.write(frame)

        cv2.imshow("Screw Detection", frame)
        cv2.waitKey(1)

    # Median background is less sensitive to occasional noise
    background = np.median(
        np.array(background_samples),
        axis=0
    ).astype(np.uint8)

    print("Background ready. Waiting for screw...")

    detection_count = 0

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Camera frame failed.")
            continue

        roi = frame[y1:y2, x1:x2]

        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)

        # Compare current image against background
        difference = cv2.absdiff(background, gray)

        _, threshold = cv2.threshold(
            difference,
            PIXEL_THRESHOLD,
            255,
            cv2.THRESH_BINARY
        )

        # Remove small noise
        kernel = np.ones((3, 3), np.uint8)
        threshold = cv2.morphologyEx(
            threshold,
            cv2.MORPH_OPEN,
            kernel
        )

        changed_pixels = cv2.countNonZero(threshold)
        total_pixels = threshold.shape[0] * threshold.shape[1]

        change_ratio = changed_pixels / total_pixels

        # Require multiple consecutive detections
        if change_ratio > CHANGE_THRESHOLD:
            detection_count += 1
        else:
            detection_count = 0

        # Display detection information
        display = frame.copy()

        color = (0, 255, 0) if detection_count > 0 else (0, 0, 255)

        cv2.rectangle(
            display,
            (x1, y1),
            (x2, y2),
            color,
            4
        )

        cv2.putText(
            display,
            f"Change: {change_ratio * 100:.1f}%",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        if writer is not None:
            writer.write(frame)

        cv2.imshow("Screw Detection", display)
        cv2.imshow("Difference", threshold)

        if detection_count >= CONSECUTIVE_FRAMES:

            print("SCREW DETECTED!")

            cap.release()

            if writer is not None:
                writer.release()

            cv2.destroyAllWindows()

            return True

        # Press Q to stop manually
        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("Detection stopped manually.")

            cap.release()

            if writer is not None:
                writer.release()

            cv2.destroyAllWindows()

            return False
