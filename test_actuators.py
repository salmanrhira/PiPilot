
from actuators import (
    init_actuators,
    execute_action,
    cleanup_actuators
)
import time

if not init_actuators():
    raise SystemExit("Actuator initialization failed")

try:
    tests = [
        "led_red",
        "led_green",
        "led_blue",
        "led_on",
        "led_blink",
        "led_rainbow",
        "buzzer_on",
        "buzzer_off"
    ]

    for action in tests:
        print("Testing:", action)
        execute_action({"action": action})
        time.sleep(1)

    execute_action({
        "action": "lcd_show",
        "text": "PiPilot Test",
        "line2": "All actuators OK"
    })

    time.sleep(3)

finally:
    cleanup_actuators()
