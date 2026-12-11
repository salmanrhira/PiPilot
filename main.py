from datetime import datetime
import time
import sys
import subprocess
import select
import queue

from llm_engine import interpret_command
from safety import validate_command

from actuators import (
    init_actuators,
    execute_action,
    display_message,
    alarm_on,
    alarm_off,
    cleanup_actuators
)

from sensors import (
    init_sensors,
    read_temperature,
    read_humidity,
    read_distance,
    read_gas,
    read_all_sensors,
    cleanup_sensors
)

from database import init_database, is_monitoring_enabled
from rule_engine import evaluate_rules


# ---------------- CONFIGURATION ----------------

TEMP_LIMIT = 29.0
DISTANCE_LIMIT = 10.0

alarm_active = False

last_sensor_check = 0
last_rule_check = 0

last_temperature = None
last_humidity = None
last_distance = None
last_gas = None
last_status_display = 0
last_monitor_log = 0
status_screen_index = 0
status_screen_index = 0
# ---------------- SECURITE ----------------

def check_dangers():
    global alarm_active, last_sensor_check
    global last_temperature, last_distance, last_gas

    now = time.monotonic()

    if now - last_sensor_check >= 2:
        last_sensor_check = now

        try:
            last_temperature = read_temperature()
        except Exception as error:
            print("Temperature error:", error)

        try:
            last_gas = read_gas()
        except Exception as error:
            print("Gas error:", error)

    try:
        last_distance = read_distance()
    except Exception as error:
        print("Distance error:", error)

    danger_temp = (
        last_temperature is not None
        and last_temperature > TEMP_LIMIT
    )

    danger_gas = (
        isinstance(last_gas, dict)
        and last_gas.get("detected") is True
    )

    danger_distance = (
        last_distance is not None
        and last_distance <= DISTANCE_LIMIT
    )

    danger = danger_temp or danger_gas or danger_distance

    if danger and not alarm_active:
        alarm_active = True
        print("!!! ATTENTION : DANGER DETECTE !!!")
        alarm_on()

    elif not danger and alarm_active:
        alarm_active = False
        print("Dangers disparus")
        alarm_off()

    return danger


# ---------------- MOTEUR DE REGLES ----------------

def check_automatic_rules():
    global last_rule_check, last_humidity

    now = time.monotonic()

    # Evaluation toutes les 2 secondes
    if now - last_rule_check < 2:
        return

    last_rule_check = now

    if not is_monitoring_enabled():
        return

    try:
        last_humidity = read_humidity()

        gas_value = None
        if isinstance(last_gas, dict):
            gas_value = last_gas.get("digital_value")
        elif last_gas is not None:
            gas_value = last_gas

        sensor_values = {
            "temperature": last_temperature,
            "humidity": last_humidity,
            "distance": last_distance,
            "gas": gas_value
        }

        results = evaluate_rules(sensor_values)

        for result in results:
            if result["triggered"]:
                print(
                    "Regle active:",
                    result["rule"],
                    "| Valeur:",
                    result["value"]
                )

    except Exception as error:
        print("Erreur moteur de regles:", error)


# ---------------- RECONNAISSANCE VOCALE ----------------




def run_voice():
    print("\nActivation reconnaissance vocale...")

    # Liberer les ressources avant de lancer le module vocal
    cleanup_sensors()
    cleanup_actuators()

    action = None

    try:
        result = subprocess.run(
            [sys.executable, "voice_control.py"],
            capture_output=True,
            text=True,
            check=False
        )

        print(result.stdout)

        if result.stderr:
            print("Voice error:", result.stderr)

        # Recuperer la commande reconnue
        for line in result.stdout.splitlines():
            if line.startswith("ACTION:"):
                action = line.split(":", 1)[1].strip()
                break

    finally:
        print("\nRetour au mode surveillance...")

        if not init_actuators():
            raise RuntimeError("Actuator reinitialization failed")

        if not init_sensors():
            raise RuntimeError("Sensor reinitialization failed")

    # Executer l'action avec les actionneurs du programme principal
    if action:
        command = {"action": action}
        valid, message = validate_command(command)

        if valid:
            execute_action(command)
            print("Commande executee :", action)
        else:
            print("Commande refusee :", message)

    else:
        print("Aucune commande vocale reconnue.")

    print("Surveillance reprise.")


# ---------------- EXECUTION DES COMMANDES ----------------

def process_single_action(command):
    action = command.get("action")

    try:
        if action == "read_temperature":
            value = read_temperature()
            print("Temperature:", value, "C")
            display_message("Temperature", f"{value} C")

        elif action == "read_humidity":
            value = read_humidity()
            print("Humidite:", value, "%")
            display_message("Humidite", f"{value} %")

        elif action == "read_distance":
            value = read_distance()
            print("Distance:", value, "cm")
            display_message("Distance", f"{value} cm")

        elif action == "read_gas":
            value = read_gas()
            print("Gaz:", value)

            if isinstance(value, dict):
                detected = value.get("detected", False)
            else:
                detected = value == 0

            display_message(
                "GAZ DETECTE" if detected else "Gaz non detecte",
                ""
            )

        elif action == "read_all_sensors":
            result = read_all_sensors()
            print("Capteurs:", result)
            display_message("Capteurs lus", "Voir terminal")

        else:
            execute_action(command)

    except Exception as error:
        print("Erreur commande:", error)
        display_message("Erreur commande", "")


def process_text_command(text):
    command = interpret_command(text)
    print("Commande IA:", command)

    if not isinstance(command, dict):
        print("Commande invalide")
        return

    valid, message = validate_command(command)

    if not valid:
        print("Commande refusee:", message)
        display_message("Commande refusee", "")
        return

    if "actions" in command:
        for item in command["actions"]:
            process_single_action(item)
    else:
        process_single_action(command)
# ---------------- INTERFACE WEB ----------------

web_commands = queue.Queue()

def enqueue_web_action(command):
    web_commands.put(command)

def get_dashboard_state():
    gas_detected = None

    if isinstance(last_gas, dict):
        gas_detected = last_gas.get("detected")

    return {
        "temperature": last_temperature,
        "humidity": last_humidity,
        "distance": last_distance,
        "gas_detected": gas_detected,
        "alarm_active": alarm_active
    }

def process_web_commands():
    while not web_commands.empty():
        command = web_commands.get()

        valid, message = validate_command(command)

        if valid:
            process_single_action(command)
        else:
            print("Commande Web refusee:", message)

# ---------------- PROGRAMME PRINCIPAL ----------------

def update_status_display():
    global last_status_display, status_screen_index

    now = time.monotonic()

    if now - last_status_display < 4:
        return

    last_status_display = now

    current_time = datetime.now().strftime("%H:%M")

    if status_screen_index == 0:
        display_message(
            "PiPilot PRET",
            "Texte: terminal"
        )

    elif status_screen_index == 1:
        display_message(
            "Voix: bouton PTT",
            "Maintenir bouton"
        )

    else:
        if last_temperature is not None:
            display_message(
                f"Temp: {last_temperature:.1f} C",
                f"Heure: {current_time}"
            )
        else:
            display_message(
                "Surveillance ON",
                f"Heure: {current_time}"
            )

    status_screen_index = (status_screen_index + 1) % 3

def display_monitoring_status():
    global last_monitor_log

    now = time.monotonic()

    if now - last_monitor_log < 5:
        return

    last_monitor_log = now

    print("\n========== SURVEILLANCE PiPilot ==========")
    print("Etat : ACTIVE")
    print("Temperature :", last_temperature, "C")
    print("Distance :", last_distance, "cm")
    print("Gaz :", last_gas)
    print("Alarme :", "ACTIVE" if alarm_active else "Aucune")
    print("==========================================\n")


def main():
    print("========== PiPilot ==========")

    init_database()

    if not init_actuators():
        print("Erreur initialisation actionneurs")
        return

    if not init_sensors():
        cleanup_actuators()
        print("Erreur initialisation capteurs")
        return

    try:
        print("Surveillance active.")
        print("Tape 'voice' pour activer la reconnaissance vocale.")
        print("Tape une commande texte ou 'exit'.")

        display_message("PiPilot Ready", "Surveillance ON")

        while True:

            process_web_commands()

            # Surveillance de securite
            check_dangers()
            display_monitoring_status()

            # Evaluation des regles personnelles
            check_automatic_rules()

            if not alarm_active:
                update_status_display()

            # Lire les commandes du terminal
            ready, _, _ = select.select(
                [sys.stdin], [], [], 0.05
            )

            if ready:
                text = sys.stdin.readline().strip()

                if text.lower() in ("exit", "quit"):
                    break

                elif text.lower() == "voice":
                    run_voice()

                elif text:
                    process_text_command(text)

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("Arret demande")

    finally:
        cleanup_sensors()
        cleanup_actuators()
        print("PiPilot arrete")


if __name__ == "__main__":
    main()
