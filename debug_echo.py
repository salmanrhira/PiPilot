import time
import lgpio

chip = lgpio.gpiochip_open(0)

TRIG = 5
ECHO = 6

lgpio.gpio_claim_output(chip, TRIG, 0)
lgpio.gpio_claim_input(chip, ECHO)

try:
    for i in range(10):
        lgpio.gpio_write(chip, TRIG, 0)
        time.sleep(0.05)

        print(
            "Avant trigger:",
            lgpio.gpio_read(chip, ECHO)
        )

        lgpio.gpio_write(chip, TRIG, 1)
        time.sleep(0.00001)
        lgpio.gpio_write(chip, TRIG, 0)

        time.sleep(0.01)

        print(
            "Apres trigger:",
            lgpio.gpio_read(chip, ECHO)
        )

        time.sleep(0.5)

finally:
    lgpio.gpiochip_close(chip)
