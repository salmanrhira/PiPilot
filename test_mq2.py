
import time
import lgpio

MQ2_PIN = 16

chip = lgpio.gpiochip_open(0)
lgpio.gpio_claim_input(chip, MQ2_PIN)

print("PiPilot - MQ2 Gas Sensor Test")
print("--------------------------------")

try:
    for i in range(30):
        value = lgpio.gpio_read(chip, MQ2_PIN)

        if value == 0:
            print("Digital output LOW - Threshold triggered")
        else:
            print("Digital output HIGH - Threshold not triggered")

        time.sleep(1)

except KeyboardInterrupt:
    print("Test stopped")

finally:
    lgpio.gpiochip_close(chip)
    print("MQ2 test finished")
