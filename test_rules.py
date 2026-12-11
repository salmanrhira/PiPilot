from actuators import init_actuators, cleanup_actuators
from rule_engine import evaluate_rules

try:
    init_actuators()

    print("Test 1 - Temperature 32:")
    print(evaluate_rules({"temperature": 32}))

    print("Test 2 - Temperature 33:")
    print(evaluate_rules({"temperature": 33}))

    print("Test 3 - Temperature 25:")
    print(evaluate_rules({"temperature": 25}))

    print("Test 4 - Temperature 32:")
    print(evaluate_rules({"temperature": 32}))

finally:
    cleanup_actuators()
