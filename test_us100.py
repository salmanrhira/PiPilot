import time
from sensors import init_sensors, read_distance, cleanup_sensors

try:
    init_sensors()

    print("US-100 TEST START")

    for i in range(15):
        distance = read_distance()
        print(f"Mesure {i+1}: {distance} cm")
        time.sleep(0.5)

finally:
    cleanup_sensors()
