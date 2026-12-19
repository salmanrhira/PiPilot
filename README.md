# PiPilot

Système embarqué sur Raspberry Pi combinant surveillance environnementale, pilotage d'actionneurs, commandes en langage naturel via un LLM local (Ollama), reconnaissance vocale UART et tableau de bord web Flask.

## Fonctionnalités

- Lecture continue des capteurs : température, humidité, distance et gaz.
- Alarme automatique (LED RGB rouge clignotante, buzzer et message sur écran LCD) lorsqu'un seuil de danger est dépassé : température > 29.0 °C, distance <= 10.0 cm ou gaz détecté par le MQ-2.
- Moteur de règles automatiques persistées dans SQLite (`pipilot.db`), évaluées toutes les 2 secondes sur front montant (`then_actions`) et descendant (`else_actions`).
- Interprétation de commandes texte en français, anglais ou darija marocaine (alphabet latin ou arabe) via le modèle local `qwen2.5:1.5b` sous Ollama, avec validation stricte avant exécution (`safety.py`).
- Support des requêtes multi-actions (jusqu'à 5 actions par commande).
- Commande vocale via un module UART externe (`/dev/serial0`, 9600 bauds).
- Interface web locale sur le port 5000 pour suivre l'état des capteurs et piloter la LED RGB ou le buzzer.

## Matériel et câblage (numérotation BCM)

### Capteurs (`sensors.py`)

| Composant | Rôle | Broche(s) |
|-----------|------|-----------|
| DHT22 | Température et humidité | GPIO 4 |
| US-100 | Distance ultrason (2–450 cm) | TRIG : GPIO 5, ECHO : GPIO 6 |
| MQ-2 | Détection de gaz (sortie numérique active à l'état bas) | GPIO 16 |

### Actionneurs (`actuators.py`)

| Composant | Détails | Broche(s) / Adresse |
|-----------|---------|---------------------|
| LCD 16x2 I2C (PCF8574) | Affichage d'état et d'alertes | Bus I2C 1, adresse `0x3F` |
| LED RGB | Indicateur visuel et alarme | R : GPIO 17, G : GPIO 27, B : GPIO 22 |
| Buzzer | Alarme sonore | GPIO 24 |

### Module vocal (`voice_control.py`, `train_voice.py`)

| Composant | Interface | Paramètres |
|-----------|-----------|------------|
| Module de reconnaissance vocale | UART | `/dev/serial0`, 9600 bauds |

## Installation

Ce projet est prévu pour Raspberry Pi OS (Linux). `main.py` utilise `select.select` sur `sys.stdin` ainsi que les bibliothèques matérielles du Raspberry Pi (`lgpio`, `gpiozero`, `adafruit-dht`, `RPLCD`).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Pour l'interprétation des commandes en langage naturel, installer Ollama puis télécharger le modèle configuré dans `llm_engine.py` :

```bash
ollama pull qwen2.5:1.5b
```

Note : `requirements.txt` est issu d'un `pip freeze` complet du Raspberry Pi et inclut donc des paquets système.

## Utilisation

### Lancer le système avec le tableau de bord web

```bash
python3 app.py
```

Le dashboard est accessible à l'adresse `http://<IP_DU_RASPBERRY>:5000`. Flask s'exécute dans un thread séparé et transmet les actions via une file d'attente afin que `main.py` reste le seul propriétaire des GPIO.

### Lancer uniquement en mode terminal

```bash
python3 main.py
```

Une fois démarré, le terminal accepte :
- une commande en langage naturel (ex. `allume la led verte`, `turn on red`, `ch7al daraja`)
- `voice` pour libérer temporairement les GPIO et lancer une écoute vocale de 8 secondes (`voice_control.py`)
- `exit` ou `quit` pour arrêter proprement le programme

### Entraîner les commandes vocales

```bash
python3 train_voice.py
```

Correspondance entre les enregistrements vocaux et les actions (`voice_control.py`) :

| ID | Mot entraîné | Action |
|----|--------------|--------|
| 0 | `ON` | `led_on` |
| 1 | `OFF` | `led_off` |
| 2 | `RED ON` | `led_red` |
| 3 | `GREEN ON` | `led_green` |
| 4 | `BLUE ON` | `led_blue` |
| 5 | `BLINK` | `led_blink` |
| 6 | `RAINBOW` | `led_rainbow` |

## API web (`app.py`)

| Méthode | Route | Description |
|---------|-------|-------------|
| `GET` | `/` | Interface HTML du dashboard |
| `GET` | `/api/sensors` | Dernières mesures (`temperature`, `humidity`, `distance`, `gas_detected`, `alarm_active`) |
| `POST` | `/api/action` | Envoie une commande validée par `safety.py` |

Exemple de requête `POST /api/action` :

```json
{"action": "led_green"}
```

### Actions autorisées (`safety.py`)

- LED : `led_on`, `led_off`, `led_blink`, `led_red`, `led_green`, `led_blue`, `led_white`, `led_yellow`, `led_purple`, `led_cyan`, `led_rainbow`
- Buzzer : `buzzer_on`, `buzzer_off`
- Capteurs : `read_temperature`, `read_humidity`, `read_distance`, `read_gas`, `read_all_sensors`
- Écran LCD : `lcd_show` (`text` obligatoire, `line2` optionnel, 16 caractères max par ligne)

## Structure du dépôt

```text
app.py              Serveur Flask et dashboard web
main.py             Boucle principale, surveillance, terminal et orchestration
sensors.py          Pilote des capteurs (DHT22, US-100, MQ-2)
actuators.py        Pilote des actionneurs (LCD I2C, LED RGB, buzzer)
llm_engine.py       Interprétation texte -> JSON via Ollama (qwen2.5:1.5b)
safety.py           Liste blanche et validation des commandes
database.py         Persistance SQLite (pipilot.db) des règles et paramètres
rule_engine.py      Évaluation périodique des règles automatiques
voice_control.py    Écoute UART et exécution d'une commande vocale
train_voice.py      Script d'enregistrement des commandes vocales (IDs 0 à 6)
recognize_voice.py  Script autonome de test vocal (IDs 0 à 4)
debug_echo.py       Débogage du signal ECHO du capteur US-100
test_*.py           Scripts de test matériel et logiciel par composant
app_backup.py       Sauvegarde d'une version précédente de app.py
main_backup.py      Sauvegarde d'une version précédente de main.py
```

## Notes

- Les seuils de sécurité (`TEMP_LIMIT`, `DISTANCE_LIMIT`) se trouvent en haut de `main.py`.
- La base SQLite `pipilot.db` est initialisée automatiquement au démarrage si elle n'existe pas.
- Un historique court (6 messages) est conservé en mémoire dans `llm_engine.py` pour garder le contexte des commandes successives.
