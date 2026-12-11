
import serial
import time

from safety import validate_command


# Configuration
PORT = "/dev/serial0"
BAUDRATE = 9600
LISTEN_DURATION = 8


VOICE_ACTIONS = {
    0: "led_on",
    1: "led_off",
    2: "led_red",
    3: "led_green",
    4: "led_blue",
    5: "led_blink",
    6: "led_rainbow"
}


def load_records(ser):
    # Effacer les anciens enregistrements actifs
    ser.write(bytes([0xAA, 0x02, 0x31, 0x0A]))
    time.sleep(0.3)

    response = ser.read(ser.in_waiting or 1)
    print("Clear response:", response.hex(" "))

    # Charger les commandes 0 à 6
    command = bytes([
        0xAA, 0x09, 0x30,
        0x00, 0x01, 0x02, 0x03,
        0x04, 0x05, 0x06, 0x0A
    ])

    ser.write(command)
    time.sleep(0.5)

    response = ser.read(ser.in_waiting or 1)
    print("Load response:", response.hex(" "))

    return (
        len(response) >= 4
        and response[0] == 0xAA
        and response[2] == 0x30
        and response[-1] == 0x0A
    )


def read_frame(ser):
    while True:
        first_byte = ser.read(1)

        if not first_byte:
            return None

        if first_byte[0] == 0xAA:
            break

    length_byte = ser.read(1)

    if not length_byte:
        return None

    length = length_byte[0]
    remaining = ser.read(length)

    if len(remaining) != length:
        return None

    return bytes([0xAA, length]) + remaining


def main():
    ser = None
    recognized_action = None

    try:
        # Connexion au module vocal
        ser = serial.Serial(
            PORT,
            BAUDRATE,
            timeout=0.1
        )

        time.sleep(1)

        print("\nVOICE MODULE CONNECTED")
        print("Loading trained commands...")

        if not load_records(ser):
            print("Could not load voice commands")
            return

        print("\nVoice recognition ready!")
        print("Speak now: ON, OFF, RED ON, GREEN ON, BLUE ON, BLINK or RAINBOW")

        start_time = time.monotonic()

        # Ecoute pendant 8 secondes
        while time.monotonic() - start_time < LISTEN_DURATION:

            frame = read_frame(ser)

            if frame is None:
                continue

            print("Received frame:", frame.hex(" "))

            if len(frame) < 9:
                continue

            if frame[2] == 0x0D:

                record_id = frame[5]
                signature_length = frame[7]

                if len(frame) != 9 + signature_length:
                    print("Invalid recognition frame")
                    continue

                action = VOICE_ACTIONS.get(record_id)

                print("Recognized record:", record_id)

                if action is None:
                    print("Unknown voice record")
                    continue

                command = {"action": action}
                valid, message = validate_command(command)

                if valid:
                    recognized_action = action
                    print("ACTION:" + action, flush=True)
                    break
                else:
                    print("Rejected:", message)

            elif frame[2] == 0xFF:
                print("Module error:", frame.hex(" "))

        if recognized_action is None:
            print("No voice command recognized.")

    except Exception as error:
        print("Voice module error:", error)

    finally:
        if ser is not None and ser.is_open:
            ser.close()

        print("Voice control closed.")


if __name__ == "__main__":
    main()
