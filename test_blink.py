from actuators import init_actuators, execute_action, cleanup_actuators

try:
    if init_actuators():
        print("Testing red blink...")
        execute_action({"action": "led_blink"})
        print("Blink test completed")

finally:
    cleanup_actuators()
