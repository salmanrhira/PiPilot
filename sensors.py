
import time
import lgpio
import board
import adafruit_dht

# GPIO configuration (BCM numbering)
DHT_PIN = board.D4
TRIG_PIN = 5
ECHO_PIN = 6
MQ2_PIN = 16

chip = None
dht = None


def init_sensors():
    global chip, dht

    try:
        chip = lgpio.gpiochip_open(0)

        # US-100
        lgpio.gpio_claim_output(chip, TRIG_PIN, 0)
        lgpio.gpio_claim_input(chip, ECHO_PIN)

        # MQ-2 digital output
        lgpio.gpio_claim_input(chip, MQ2_PIN)

        # DHT22
        dht = adafruit_dht.DHT22(
            DHT_PIN,
            use_pulseio=False
        )

        print("All sensors initialized")
        return True

    except Exception as error:
        print("Sensor initialization error:", error)
        return False


def read_temperature():
    if dht is None:
        raise RuntimeError("DHT22 not initialized")

    return dht.temperature


def read_humidity():
    if dht is None:
        raise RuntimeError("DHT22 not initialized")

    return dht.humidity



def read_distance():
    if chip is None:
        raise RuntimeError("US-100 not initialized")

    # Repos du signal TRIG
    lgpio.gpio_write(chip, TRIG_PIN, 0)
    time.sleep(0.000005)

    # Impulsion de déclenchement de 10 microsecondes
    lgpio.gpio_write(chip, TRIG_PIN, 1)
    time.sleep(0.00001)
    lgpio.gpio_write(chip, TRIG_PIN, 0)

    timeout = 0.05
    start_wait = time.monotonic()

    # Attendre le début de l'impulsion ECHO
    while lgpio.gpio_read(chip, ECHO_PIN) == 0:
        if time.monotonic() - start_wait > timeout:
            print("US-100: Echo start timeout")
            return None

    pulse_start = time.monotonic()

    # Attendre la fin de l'impulsion ECHO
    while lgpio.gpio_read(chip, ECHO_PIN) == 1:
        if time.monotonic() - pulse_start > timeout:
            print("US-100: Echo end timeout")
            return None

    pulse_end = time.monotonic()

    duration = pulse_end - pulse_start

    distance = (duration * 34300) / 2

    if distance < 2 or distance > 450:
        return None

    return round(distance, 2)


def read_gas():
    if chip is None:
        raise RuntimeError("MQ-2 not initialized")

    value = lgpio.gpio_read(chip, MQ2_PIN)

    return {
        "digital_value": value,
        "detected": value == 0
    }


def read_all_sensors():
    results = {}

    try:
        results["temperature"] = read_temperature()
        results["humidity"] = read_humidity()
    except RuntimeError as error:
        results["dht22_error"] = str(error)

    try:
        results["distance_cm"] = read_distance()
    except Exception as error:
        results["distance_error"] = str(error)

    try:
        results["gas"] = read_gas()
    except Exception as error:
        results["gas_error"] = str(error)

    return results


def cleanup_sensors():
    global chip, dht

    if dht is not None:
        dht.exit()
        dht = None

    if chip is not None:
        lgpio.gpiochip_close(chip)
        chip = None

    print("Sensors stopped")
