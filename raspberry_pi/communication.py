
import serial
import time

class MachineCommunication:
    def __init__(self, port="/dev/ttyACM0", baudrate=115200):
        self.esp = serial.Serial(
            port=port,
            baudrate=baudrate,
            timeout=10
        )

        time.sleep(2)
        self.esp.reset_input_buffer()

        print("Connected to ESP32")

    def send_command(self, command):
        self.esp.write(f"{command}\n".encode())
        self.esp.flush()
        print(f"Sent: {command}")

    def wait_for_response(self, expected):
        while True:
            response = self.esp.readline().decode().strip()

            if response:
                print(f"ESP32: {response}")

            if response == expected:
                return True

    def stop_conveyor(self):
        self.send_command("STOP")
        return self.wait_for_response("STOPPED")

    def sort_screw(self, result):
        self.send_command(result)
        return self.wait_for_response("READY")

    def close(self):
        self.esp.close()
