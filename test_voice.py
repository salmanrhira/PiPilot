
import serial
import time

try:
    vr = serial.Serial(
        "/dev/serial0",
        9600,
        timeout=2
    )

    time.sleep(0.5)

    # Query module settings
    vr.write(bytes.fromhex("AA 02 00 0A"))

    time.sleep(1)

    response = vr.read(20)

    print("Voice Module response:", response.hex(" ").upper())

    if response.startswith(b"\xAA"):
        print("VOICE MODULE CONNECTED!")
    else:
        print("No response. Check UART wiring.")

    vr.close()

except Exception as e:
    print("Error:", e)
