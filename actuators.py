
from RPLCD.i2c import CharLCD
from gpiozero import RGBLED, Buzzer
from time import sleep

# ==============================
# CONFIGURATION MATERIELLE
# ==============================

LCD_ADDRESS = 0x3F

RED_PIN = 17
GREEN_PIN = 27
BLUE_PIN = 22

BUZZER_PIN = 24

lcd = None
rgb = None
buzzer = None


# ==============================
# INITIALISATION
# ==============================

def init_actuators():
    global lcd, rgb, buzzer

    try:
        lcd = CharLCD(
            i2c_expander="PCF8574",
            address=LCD_ADDRESS,
            port=1,
            cols=16,
            rows=2
        )

        rgb = RGBLED(
            red=RED_PIN,
            green=GREEN_PIN,
            blue=BLUE_PIN,
            active_high=True
        )

        buzzer = Buzzer(BUZZER_PIN)

        rgb.off()
        buzzer.off()

        display_message("PiPilot Ready", "System OK")

        print("LCD initialized")
        print("RGB LED initialized")
        print("Buzzer initialized")

        return True

    except Exception as error:
        print("Actuator initialization error:", error)
        cleanup_actuators()
        return False


# ==============================
# LCD
# ==============================

def display_message(line1, line2=""):
    if lcd is None:
        return

    lcd.clear()
    lcd.write_string(str(line1)[:16])

    lcd.cursor_pos = (1, 0)
    lcd.write_string(str(line2)[:16])


# ==============================
# ALARME DE DANGER
# ==============================

def alarm_on():
    if rgb is not None:
        rgb.blink(
            on_time=0.5,
            off_time=0.5,
            background=True,
            on_color=(1, 0, 0),
            off_color=(0, 0, 0)
        )

    if buzzer is not None:
        buzzer.on()

    display_message("ATTENTION!", "DANGER DETECTE")

    print("!!! ALARM ACTIVATED !!!")


def alarm_off():
    if rgb is not None:
        rgb.off()

    if buzzer is not None:
        buzzer.off()

    display_message("PiPilot Ready", "Surveillance ON")

    print("Alarm deactivated")


# ==============================
# EXECUTION DES COMMANDES
# ==============================

def execute_action(command):

    if not isinstance(command, dict):
        return False

    action = command.get("action", "")

    # LCD
    if action == "lcd_show":
        display_message(
            command.get("text", ""),
            command.get("line2", "")
        )
        return True

    # BUZZER
    if action == "buzzer_on":
        if buzzer is None:
            return False

        buzzer.on()
        display_message("BUZZER", "ON")
        return True

    if action == "buzzer_off":
        if buzzer is None:
            return False

        buzzer.off()
        display_message("BUZZER", "OFF")
        return True

    # LED
    if rgb is None:
        print("RGB LED not initialized")
        return False

    led_actions = {
        "led_on": (1, 1, 1),
        "led_off": (0, 0, 0),
        "led_red": (1, 0, 0),
        "led_green": (0, 1, 0),
        "led_blue": (0, 0, 1),
        "led_white": (1, 1, 1),
        "led_yellow": (1, 1, 0),
        "led_purple": (1, 0, 1),
        "led_cyan": (0, 1, 1)
    }

    if action == "led_blink":
        display_message("LED", "BLINKING")

        for _ in range(5):
            rgb.color = (1, 0, 0)
            sleep(0.5)

            rgb.off()
            sleep(0.5)

        rgb.off()
        return True

    if action == "led_rainbow":
        display_message("LED", "RAINBOW")

        for _ in range(3):
            rgb.color = (1, 0, 0)
            sleep(0.5)

            rgb.color = (0, 1, 0)
            sleep(0.5)

            rgb.color = (0, 0, 1)
            sleep(0.5)

        rgb.off()
        return True

    if action in led_actions:
        rgb.color = led_actions[action]

        display_message(
            "LED COMMAND",
            action.replace("led_", "").upper()
        )

        print("Executed:", action)
        return True

    print("Unsupported action:", action)
    return False


# ==============================
# NETTOYAGE
# ==============================

def cleanup_actuators():
    global lcd, rgb, buzzer

    if buzzer is not None:
        buzzer.off()
        buzzer.close()
        buzzer = None

    if rgb is not None:
        rgb.off()
        rgb.close()
        rgb = None

    if lcd is not None:
        lcd.clear()
        lcd.close()
        lcd = None

    print("Actuators stopped")
