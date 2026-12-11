
from safety import validate_command

tests = [
    {"action": "led_red"},
    {"action": "buzzer_on"},
    {"action": "read_temperature"},
    {"action": "read_all_sensors"},
    {"action": "hack_gpio"},
    {"action": "lcd_show", "text": "PiPilot Ready"},
    {"action": "lcd_show", "text": "This message is too long"}
]

for command in tests:
    valid, message = validate_command(command)
    print(command, "->", valid, "|", message)
