from database import *

init_database()

rule_id = create_rule(
    "Temperature high",
    "temperature",
    "greater_than",
    30,
    [{"action": "led_red"}, {"action": "buzzer_on"}]
)

print("Created:", rule_id)
print("Rules:", get_rules())

set_monitoring(False)
print("Monitoring:", is_monitoring_enabled())

set_monitoring(True)
print("Monitoring:", is_monitoring_enabled())
