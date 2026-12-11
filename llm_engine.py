
import json
import ollama

MODEL = "qwen2.5:1.5b"

conversation_history = []

MAX_HISTORY = 6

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

SYSTEM_PROMPT = """
You are PiPilot, an intelligent Raspberry Pi assistant.
Understand the USER'S INTENTION, not just exact words.

Understand:
- French, English and Moroccan Darija.
- Darija written in Arabic or Latin characters.
- Informal language, spelling mistakes and synonyms.
- Short and indirect requests.

IMPORTANT DARIJA INTERPRETATION:
"chouf lia ch7al f daraja" = read_temperature
"ch7al daraja" = read_temperature
"9iss skhouna" = read_temperature
"tfi dak daw" = led_off
"tfi ddo" = led_off
"bghit loun khder" = led_green
"bghit loun 7mer" = led_red
"bghit loun zre9" = led_blue
"ch3el ddo" = led_on
"khlli ddo yremch" = led_blink
"9iss lbo3d" = read_distance
"9iss rtooba" = read_humidity
"9iss lgaz" = read_gas

INTENT RULES:
- Temperature questions -> read_temperature.
- Humidity questions -> read_humidity.
- Object proximity/distance -> read_distance.
- Gas or smoke questions -> read_gas.
- General environment safety questions -> read_all_sensors.
- Turning off means led_off, never led_blink.
- A requested color must match that exact color.
- "Different colors", "color show" -> led_rainbow.
- If the intention is ambiguous, return invalid.
- Never invent sensor measurements.

AVAILABLE ACTIONS:
led_on, led_off, led_blink,
led_red, led_green, led_blue,
led_white, led_yellow, led_purple,
led_cyan, led_rainbow,
buzzer_on, buzzer_off,
read_temperature, read_humidity,
read_distance, read_gas, read_all_sensors,
lcd_show.

OUTPUT:
Return ONLY valid JSON.

Examples:
"Give me some light" -> {"action":"led_on"}
"Make it stop shining" -> {"action":"led_off"}
"Chouf lia ch7al f daraja" -> {"action":"read_temperature"}
"Bghit loun khder" -> {"action":"led_green"}
"Is something near me?" -> {"action":"read_distance"}
"Is the environment safe?" -> {"action":"read_all_sensors"}
"Make the light dance" -> {"action":"led_rainbow"}
"Show welcome on screen" ->
{"action":"lcd_show","text":"Welcome","line2":"PiPilot Ready"}

For unknown or ambiguous requests:
{"action":"invalid"}

MULTI-ACTION OUTPUT IS STRICT:

Never return extra action names as JSON keys.

If two or more actions are requested, ALWAYS use:
{"actions":[
{"action":"led_green"},
{"action":"read_temperature"}
]}

Another example:
"Check all sensors and turn on red"
must return:
{"actions":[
{"action":"read_all_sensors"},
{"action":"led_red"}
]}

Never return:
{"action":"led_green","temperature":"read_temperature"}
"""


def interpret_command(user_text):
    global conversation_history

    if not isinstance(user_text, str) or not user_text.strip():
        return {"action": "invalid"}

    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_text.strip()})

        response = ollama.chat(
            model=MODEL,
            messages=messages,
            format="json",
            options={
                "temperature": 0,
                "num_predict": 180
            }
        )

        result = json.loads(response["message"]["content"])

        if not isinstance(result, dict):
            return {"action": "invalid"}

        if "actions" in result:
            if not isinstance(result["actions"], list):
                return {"action": "invalid"}
            if not 1 <= len(result["actions"]) <= 5:
                return {"action": "invalid"}
            if any(
                not isinstance(item, dict)
                or item.get("action") not in ALLOWED_ACTIONS
                for item in result["actions"]
            ):
                return {"action": "invalid"}

        elif result.get("action") not in ALLOWED_ACTIONS | {"invalid"}:
            return {"action": "invalid"}

        conversation_history.append({
            "role": "user",
            "content": user_text.strip()
        })
        conversation_history.append({
            "role": "assistant",
            "content": json.dumps(result)
        })

        conversation_history = conversation_history[-MAX_HISTORY:]

        return result

    except Exception as error:
        print("AI error:", error)
        return {"action": "invalid"}
