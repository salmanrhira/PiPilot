
import time
from sensors import (
    init_sensors,
    read_all_sensors,
    cleanup_sensors
)

if not init_sensors():
    print("Sensor initialization failed")
    raise SystemExit(1)

try:
    print("PiPilot - Integrated Sensor Test")

    for i in range(5):
        print("\nSensor readings:")
        print(read_all_sensors())
        time.sleep(2)

except KeyboardInterrupt:
    print("Test stopped")

finally:
    cleanup_sensors()
