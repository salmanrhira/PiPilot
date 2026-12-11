
import serial
import time

PORT = "/dev/serial0"
BAUD = 9600

WORDS = {
    0: "ON",
    1: "OFF",
    2: "RED ON",
    3: "GREEN ON",
    4: "BLUE ON"
}

def read_exact(ser, n):
    data = b""
    while len(data) < n:
        part = ser.read(n - len(data))
        if not part:
            return None
        data += part
    return data

def read_frame(ser):
    while True:
        b = ser.read(1)
        if not b:
            return None
        if b == b"\xAA":
            break

    header = read_exact(ser, 1)
    if header is None:
        return None

    rest = read_exact(ser, header[0])
    if rest is None:
        return None

    return b"\xAA" + header + rest

with serial.Serial(PORT, BAUD, timeout=2) as ser:
    time.sleep(0.5)
    ser.reset_input_buffer()

    # Clear recognizer
    ser.write(bytes.fromhex("AA 02 31 0A"))
    ser.flush()
    print("Clear:", read_frame(ser))

    # Load Records 0 to 4 together
    ser.write(bytes.fromhex("AA 07 30 00 01 02 03 04 0A"))
    ser.flush()

    response = read_frame(ser)

    if response is None:
        print("No loading response")
        raise SystemExit

    print("Load:", response.hex(" ").upper())

    if response[2] != 0x30 or response[3] != 5:
        print("Five records not loaded correctly")
        raise SystemExit

    print("\nALL FIVE COMMANDS LOADED!")
    print("Speak your commands. CTRL+C to stop.")

    while True:
        frame = read_frame(ser)

        if frame and len(frame) >= 8 and frame[2] == 0x0D:
            record_id = frame[5]
            print("Recognized:", WORDS.get(record_id, "UNKNOWN"))
            print("Record ID:", record_id)

