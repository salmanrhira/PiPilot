
from database import get_rules
from actuators import execute_action

# Mémorise l'état précédent de chaque règle
previous_states = {}


def evaluate_rules(sensor_values):
    results = []

    for rule in get_rules(enabled_only=True):
        rule_id = rule["id"]
        sensor = rule["sensor"]

        if sensor not in sensor_values:
            continue

        value = sensor_values[sensor]

        if value is None:
            continue

        threshold = rule["threshold"]
        operator = rule["operator"]

        if operator == "greater_than":
            condition = value > threshold
        elif operator == "less_than":
            condition = value < threshold
        else:
            condition = value == threshold

        previous = previous_states.get(rule_id, False)

        # Exécuter les actions seulement au déclenchement
        if condition and not previous:
            for action in rule["then_actions"]:
                execute_action(action)

        # Actions optionnelles lorsque la condition redevient fausse
        elif not condition and previous:
            for action in rule["else_actions"]:
                execute_action(action)

        previous_states[rule_id] = condition

        results.append({
            "rule": rule["name"],
            "value": value,
            "triggered": condition
        })

    return results
