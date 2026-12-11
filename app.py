
from flask import Flask, jsonify, render_template_string, request
import threading
import main as pipilot

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PiPilot Dashboard</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0; padding: 20px;
    font-family: Arial, sans-serif;
    background: #101827; color: white;
}
header {
    display: flex; justify-content: space-between;
    align-items: center; flex-wrap: wrap; gap: 12px;
}
h1 { color: #55d6a0; }
.status {
    background: #145c42; padding: 10px 15px;
    border-radius: 20px;
}
.grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
    gap: 15px;
}
.card {
    background: #1d293b; padding: 20px;
    border-radius: 15px; margin-top: 20px;
}
.value { font-size: 28px; font-weight: bold; margin-top: 12px; }
button {
    border: 0; border-radius: 10px;
    padding: 13px 18px; margin: 5px;
    color: white; font-size: 15px; cursor: pointer;
}
.red { background: #c83e4d; }
.green { background: #198754; }
.blue { background: #286bd1; }
.stop { background: #555; }
#message { color: #55d6a0; margin-top: 15px; }
</style>
</head>
<body>

<header>
    <h1>PiPilot</h1>
    <span class="status" id="connection">● Connexion...</span>
</header>

<h2>Surveillance des capteurs</h2>

<div class="grid">
    <div class="card">
        Température
        <div class="value" id="temperature">-- °C</div>
    </div>
    <div class="card">
        Humidité
        <div class="value" id="humidity">-- %</div>
    </div>
    <div class="card">
        Distance
        <div class="value" id="distance">-- cm</div>
    </div>
    <div class="card">
        Gaz MQ-2
        <div class="value" id="gas">--</div>
    </div>
</div>

<div class="card">
    <h2>Commande LED RGB</h2>
    <button class="red" onclick="action('led_red')">Rouge</button>
    <button class="green" onclick="action('led_green')">Vert</button>
    <button class="blue" onclick="action('led_blue')">Bleu</button>
    <button onclick="action('led_white')">Blanc</button>
    <button class="stop" onclick="action('led_off')">Éteindre</button>
</div>

<div class="card">
    <h2>Alarme sonore</h2>
    <button class="red" onclick="action('buzzer_on')">Activer buzzer</button>
    <button class="stop" onclick="action('buzzer_off')">Arrêter buzzer</button>
</div>

<div class="card">
    <h2>État de sécurité</h2>
    <div class="value" id="alarm">--</div>
</div>

<div id="message">PiPilot prêt.</div>

<script>
async function updateSensors() {
    try {
        const response = await fetch('/api/sensors');
        if (!response.ok) throw new Error("Erreur serveur");

        const data = await response.json();

        document.getElementById('temperature').textContent =
            data.temperature == null ? '-- °C' : data.temperature + ' °C';

        document.getElementById('humidity').textContent =
            data.humidity == null ? '-- %' : data.humidity + ' %';

        document.getElementById('distance').textContent =
            data.distance == null ? '-- cm' : data.distance + ' cm';

        document.getElementById('gas').textContent =
            data.gas_detected == null ? '--' :
            data.gas_detected ? 'Détecté' : 'Normal';

        document.getElementById('alarm').textContent =
            data.alarm_active ? 'ALARME ACTIVE' : 'Aucun danger signalé';

        document.getElementById('connection').textContent =
            '● PiPilot connecté';

    } catch (error) {
        document.getElementById('connection').textContent =
            '● Serveur indisponible';
    }
}

async function action(name) {
    try {
        const response = await fetch('/api/action', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({action: name})
        });

        const data = await response.json();
        document.getElementById('message').textContent = data.message;

    } catch (error) {
        document.getElementById('message').textContent =
            'Impossible d’envoyer la commande.';
    }
}

updateSensors();
setInterval(updateSensors, 2000);
</script>

</body>
</html>
"""


@app.route("/")
def dashboard():
    return render_template_string(HTML)


@app.route("/api/sensors")
def sensors():
    return jsonify(pipilot.get_dashboard_state())


@app.route("/api/action", methods=["POST"])
def action():
    data = request.get_json(silent=True) or {}
    action_name = data.get("action")

    if not isinstance(action_name, str):
        return jsonify({"message": "Commande invalide"}), 400

    command = {"action": action_name}
    valid, message = pipilot.validate_command(command)

    if not valid:
        return jsonify({"message": message}), 400

    pipilot.enqueue_web_action(command)

    return jsonify({
        "message": "Commande envoyée à PiPilot : " + action_name
    })


if __name__ == "__main__":
    # Flask tourne dans un thread séparé.
    # main.py reste le seul propriétaire des GPIO.
    web_thread = threading.Thread(
        target=lambda: app.run(
            host="0.0.0.0",
            port=5000,
            debug=False,
            use_reloader=False,
            threaded=True
        ),
        daemon=True
    )
    web_thread.start()

    print("Interface Web PiPilot démarrée.")
    print("Ouvre http://IP_DU_RASPBERRY:5000")

    # Lance le système principal et sa surveillance.
    pipilot.main()
