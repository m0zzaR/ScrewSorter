import cv2
import numpy as np


# Camera resolution used when the inspection ROI was measured.
REFERENCE_WIDTH = 2048
REFERENCE_HEIGHT = 1538

# Inspection region (reference coordinates).
X1_REF = 800
Y1_REF = 230
X2_REF = 1000
Y2_REF = 1140

BACKGROUND_FRAMES = 30
PIXEL_THRESHOLD = 25
CHANGE_THRESHOLD = 0.03
CONSECUTIVE_FRAMES = 5
CLEAR_CONSECUTIVE_FRAMES = 8


class ScrewDetector:
    def __init__(self, camera_index=0):
        self.cap = cv2.VideoCapture(camera_index)

        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera.")

        # Allow the camera to initialize.
        for _ in range(10):
            self.cap.read()

        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Camera resolution: {self.width} x {self.height}")

        sx = self.width / REFERENCE_WIDTH
        sy = self.height / REFERENCE_HEIGHT

        self.x1 = int(X1_REF * sx)
        self.y1 = int(Y1_REF * sy)
        self.x2 = int(X2_REF * sx)
        self.y2 = int(Y2_REF * sy)

        if not (0 <= self.x1 < self.x2 <= self.width and
                0 <= self.y1 < self.y2 <= self.height):
            self.close()
            raise RuntimeError("Inspection ROI is outside the camera frame.")

        print(
            f"Inspection region: ({self.x1}, {self.y1}) "
            f"to ({self.x2}, {self.y2})"
        )

        self.background = self._build_background()

    def _read_gray_roi(self):
        ret, frame = self.cap.read()

        if not ret:
            raise RuntimeError("Could not read a frame from the camera.")

        roi = frame[self.y1:self.y2, self.x1:self.x2]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        return frame, gray

    def _change_ratio(self, gray):
        difference = cv2.absdiff(self.background, gray)

        _, threshold = cv2.threshold(
            difference,
            PIXEL_THRESHOLD,
            255,
            cv2.THRESH_BINARY
        )

        kernel = np.ones((3, 3), np.uint8)
        threshold = cv2.morphologyEx(
            threshold,
            cv2.MORPH_OPEN,
            kernel
        )

        changed = cv2.countNonZero(threshold)
        total = threshold.shape[0] * threshold.shape[1]
        return changed / total, threshold

    def _build_background(self):
        print("Building background. Keep the inspection region empty.")
        samples = []

        for _ in range(BACKGROUND_FRAMES):
            _, gray = self._read_gray_roi()
            samples.append(gray)
            cv2.waitKey(1)

        background = np.median(
            np.asarray(samples),
            axis=0
        ).astype(np.uint8)

        print("Background reference ready.")
        return background

    def wait_for_screw(self):
        detection_count = 0
        print("Watching for the next screw...")

        while True:
            frame, gray = self._read_gray_roi()
            ratio, threshold = self._change_ratio(gray)

            if ratio > CHANGE_THRESHOLD:
                detection_count += 1
            else:
                detection_count = 0

            display = frame.copy()
            color = (0, 255, 0) if detection_count else (0, 0, 255)

            cv2.rectangle(
                display,
                (self.x1, self.y1),
                (self.x2, self.y2),
                color,
                3
            )
            cv2.putText(
                display,
                f"Change: {ratio * 100:.1f}%",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow("Screw Detection", display)
            cv2.imshow("Difference", threshold)

            if detection_count >= CONSECUTIVE_FRAMES:
                print("SCREW DETECTED!")
                return True

            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("Detection stopped by user.")
                return False

    def wait_until_clear(self):
        """Wait until the detected screw has physically left the ROI."""
        clear_count = 0
        print("Waiting for the inspection region to become empty...")

        while clear_count < CLEAR_CONSECUTIVE_FRAMES:
            frame, gray = self._read_gray_roi()
            ratio, threshold = self._change_ratio(gray)

            if ratio <= CHANGE_THRESHOLD:
                clear_count += 1
            else:
                clear_count = 0

            display = frame.copy()
            cv2.rectangle(
                display,
                (self.x1, self.y1),
                (self.x2, self.y2),
                (255, 165, 0),
                3
            )
            cv2.putText(
                display,
                f"Clearing: {clear_count}/{CLEAR_CONSECUTIVE_FRAMES}",
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            cv2.imshow("Screw Detection", display)
            cv2.imshow("Difference", threshold)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                raise KeyboardInterrupt

        print("Inspection region clear. Ready for next screw.")

    def close(self):
        if getattr(self, "cap", None) is not None:
            self.cap.release()
        cv2.destroyAllWindows()
