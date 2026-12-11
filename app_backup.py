
from flask import Flask, jsonify, render_template_string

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
            margin: 0;
            padding: 20px;
            font-family: Arial, sans-serif;
            background: #101827;
            color: white;
        }
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
            margin-bottom: 25px;
        }
        h1 { color: #55d6a0; }
        .status {
            background: #145c42;
            padding: 10px 15px;
            border-radius: 20px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
            gap: 15px;
        }
        .card {
            background: #1d293b;
            padding: 20px;
            border-radius: 15px;
        }
        .value {
            font-size: 28px;
            font-weight: bold;
            margin-top: 12px;
        }
        .section { margin-top: 25px; }
        button {
            border: 0;
            border-radius: 10px;
            padding: 13px 18px;
            margin: 5px;
            color: white;
            background: #2878d0;
            font-size: 15px;
            cursor: pointer;
        }
        button:active { opacity: 0.7; }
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
        <span class="status">● Dashboard connecté</span>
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

    <div class="section card">
        <h2>Commande LED RGB</h2>
        <button class="red" onclick="action('led_red')">Rouge</button>
        <button class="green" onclick="action('led_green')">Vert</button>
        <button class="blue" onclick="action('led_blue')">Bleu</button>
        <button onclick="action('led_white')">Blanc</button>
        <button class="stop" onclick="action('led_off')">Éteindre</button>
    </div>

    <div class="section card">
        <h2>Alarme</h2>
        <button class="red" onclick="action('buzzer_on')">Activer buzzer</button>
        <button class="stop" onclick="action('buzzer_off')">Arrêter buzzer</button>
    </div>

    <div id="message">En attente du serveur...</div>

    <script>
        async function updateSensors() {
            try {
                const response = await fetch('/api/sensors');
                const data = await response.json();

                document.getElementById('temperature').textContent =
                    data.temperature ?? '--' + ' °C';
                document.getElementById('humidity').textContent =
                    data.humidity ?? '--' + ' %';
                document.getElementById('distance').textContent =
                    data.distance ?? '--' + ' cm';
                document.getElementById('gas').textContent =
                    data.gas_detected === null ? '--' :
                    data.gas_detected ? 'Détecté' : 'Normal';
            } catch (error) {
                document.getElementById('message').textContent =
                    'Serveur indisponible';
            }
        }

        async function action(name) {
            const response = await fetch('/api/action', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({action: name})
            });

            const data = await response.json();
            document.getElementById('message').textContent = data.message;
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
    return jsonify({
        "temperature": None,
        "humidity": None,
        "distance": None,
        "gas_detected": None
    })


@app.route("/api/action", methods=["POST"])
def action():
    return jsonify({
        "message": "Interface prête. Commande à connecter au matériel."
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
