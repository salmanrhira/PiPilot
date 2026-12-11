from llm_engine import interpret_command

commands = [
    "Allume la LED en rouge",
    "Fais clignoter la LED",
    "Active le buzzer",
    "Quelle est la température ?",
    "Quel est le taux d'humidité ?",
    "Mesure la distance",
    "Vérifie le gaz",
    "Donne-moi l'état des capteurs",
    "شعل الضو",
    "Commande inconnue"
]

for text in commands:
    result = interpret_command(text)
    print("\nUser:", text)
    print("Qwen:", result)
