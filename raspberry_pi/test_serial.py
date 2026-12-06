
import serial
import time

esp = serial.Serial("/dev/ttyACM0", 115200, timeout=3)

time.sleep(2)

while True:
    command = input("Enter STOP, GOOD, BAD, or Q: ").upper()

    if command == "Q":
        break

    esp.write((command + "\n").encode())

    print("Sent:", command)

    response = esp.readline().decode().strip()
    print("ESP32:", response)

esp.close()
