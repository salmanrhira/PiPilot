
ALLOWED_ACTIONS = {
    "led_on", "led_off", "led_blink",
    "led_red", "led_green", "led_blue",
    "led_white", "led_yellow", "led_purple",
    "led_cyan", "led_rainbow",
    "buzzer_on", "buzzer_off",
    "read_temperature", "read_humidity",
    "read_distance", "read_gas", "read_all_sensors",
    "lcd_show"
}

def validate_command(command):
    if not isinstance(command, dict):
        return False, "Invalid command"

    if command.get("action") == "invalid":
        return False, "Unknown command"

    # Support multiple actions
    if "actions" in command:
        actions = command["actions"]

        if not isinstance(actions, list) or not actions or len(actions) > 5:
            return False, "Invalid actions list"

        for item in actions:
            valid, message = validate_command(item)
            if not valid:
                return False, message

        return True, "Commands accepted"

    action = command.get("action")

    if action not in ALLOWED_ACTIONS:
        return False, "Action not allowed"

    if action == "lcd_show":
        text = command.get("text")
        line2 = command.get("line2", "")

        if not isinstance(text, str) or not text.strip() or len(text) > 16:
            return False, "Invalid LCD message"

        if not isinstance(line2, str) or len(line2) > 16:
            return False, "Invalid LCD second line"

    if "then_action" in command:
        allowed = {"led_green", "led_red", "led_blue", "led_on", "led_off"}
        if command["then_action"] not in allowed:
            return False, "Invalid automatic action"

    if "threshold" in command:
        try:
            value = float(command["threshold"])
            if not 0 <= value <= 100:
                return False, "Invalid threshold"
        except (ValueError, TypeError):
            return False, "Invalid threshold"

    if "condition" in command and command["condition"] != "below":
        return False, "Invalid condition"

    return True, "Command accepted"
