
import serial
import time

PORT = "/dev/serial0"
BAUD = 9600

COMMANDS = {
    0: "ON",
    1: "OFF",
    2: "RED ON",
    3: "GREEN ON",
    4: "BLUE ON",
    5: "BLINK",
    6: "RAINBOW"
}


def read_exact(ser, count):
    data = b""

    while len(data) < count:
        part = ser.read(count - len(data))
        if not part:
            return None
        data += part

    return data


def read_frame(ser):
    while True:
        byte = ser.read(1)

        if not byte:
            return None

        if byte == b"\xAA":
            break

    header = read_exact(ser, 1)

    if header is None:
        return None

    rest = read_exact(ser, header[0])

    if rest is None:
        return None

    return b"\xAA" + header + rest


def train_command(record_id, word):

    print("\n==============================")
    print("TRAINING:", word)
    print("RECORD ID:", record_id)
    print("==============================")

    with serial.Serial(PORT, BAUD, timeout=3) as ser:

        time.sleep(0.5)
        ser.reset_input_buffer()

        word_bytes = word.encode("ascii")

        command = bytes([
            0xAA,
            3 + len(word_bytes),
            0x21,
            record_id
        ]) + word_bytes + bytes([0x0A])

        print("Sending:", command.hex(" "))

        ser.write(command)
        ser.flush()

        deadline = time.time() + 120

        while time.time() < deadline:

            frame = read_frame(ser)

            if frame is None:
                continue

            print("Module:", frame.hex(" ").upper())

            if len(frame) < 5:
                continue

            command_type = frame[2]

            if command_type == 0x0A:
                prompt = frame[4:-1].decode(
                    "ascii",
                    errors="replace"
                )

                print("Prompt:", prompt)

                if "Speak now" in prompt:
                    print(">>> SAY:", word)

                elif "Speak again" in prompt:
                    print(">>> REPEAT:", word)

                elif "Success" in prompt:
                    print(">>> Training successful")

                elif "Can't matched" in prompt:
                    print(">>> Samples did not match. Try again.")

            elif command_type == 0x21:

                if len(frame) < 7:
                    print("Invalid result frame")
                    return False

                status = frame[5]

                if status == 0x00:
                    print("SUCCESS:", word, "trained!")
                    return True

                elif status == 0xF0:
                    print("SUCCESS: Signature truncated")
                    return True

                else:
                    print("Training failed. Status:", hex(status))
                    return False

            elif command_type == 0xFF:
                print("Module error:", frame.hex(" "))
                return False

        print("Training timeout")
        return False


def main():

    print("===== PiPilot Voice Training =====")

    for record_id, word in COMMANDS.items():

        answer = input(
            f"\nTrain {record_id}: {word}? (y/n): "
        ).strip().lower()

        if answer == "y":
            train_command(record_id, word)
            input("\nPress Enter for next command...")

    print("\nTraining session finished.")


if __name__ == "__main__":
    main()
