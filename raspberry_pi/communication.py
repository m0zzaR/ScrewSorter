import serial
import time


class MachineCommunication:
    def __init__(self, port="/dev/ttyACM0", baudrate=115200, timeout=1):
        self.esp = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=timeout,
            write_timeout=2
        )

        # Opening the serial port may reset the ESP32. Give it time to boot.
        time.sleep(2)
        self.esp.reset_input_buffer()
        print(f"Connected to ESP32 on {port}")

    def send_command(self, command):
        command = command.strip().upper()
        self.esp.write(f"{command}\n".encode("ascii"))
        self.esp.flush()
        print(f"Pi -> ESP32: {command}")

    def wait_for_response(self, expected, timeout=8):
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            line = self.esp.readline().decode("utf-8", errors="replace").strip()

            if not line:
                continue

            print(f"ESP32 -> Pi: {line}")

            if line == expected:
                return True

            if line == "SORTING BUSY":
                raise RuntimeError("ESP32 reported SORTING BUSY.")

        raise TimeoutError(f"Timed out waiting for ESP32 response: {expected}")

    def start_conveyor(self):
        # This is the only START command sent during the program.
        self.send_command("START")
        self.wait_for_response("MOTOR STARTED", timeout=8)
        print("Conveyor start command acknowledged.")

    def sort_and_wait(self, result):
        result = result.strip().upper()

        if result not in ("GOOD", "BAD"):
            raise ValueError("Sorting result must be GOOD or BAD.")

        self.send_command(result)
        self.wait_for_response("READY", timeout=10)
        print("ESP32 sorting cycle complete.")

    def close(self):
        if self.esp and self.esp.is_open:
            self.esp.close()
            print("ESP32 serial connection closed.")
