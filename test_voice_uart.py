import serial
import time

ser = serial.Serial("/dev/serial0", 9600, timeout=1)

print("UART connected")
print("Listening to voice module...")

try:
    while True:
        data = ser.read(32)

        if data:
            print("Received:", data.hex(" "))

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Test stopped")

finally:
    ser.close()
