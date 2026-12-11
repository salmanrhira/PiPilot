
from llm_engine import interpret_command

tests = [
    "J'ai besoin d'un peu de lumière",
    "Tu peux mettre la lampe en rouge ?",
    "Je ne veux plus voir cette lumière",
    "Fais-moi un petit spectacle de couleurs",
    "Est-ce que l'air est humide aujourd'hui ?",
    "Quelqu'un ou quelque chose est-il proche du capteur ?",
    "Est-ce que l'environnement est dangereux ?",
    "Chouf lia ch7al f daraja",
    "Tfi dak daw",
    "Bghit loun khder",
    "Can you check everything around you?",
    "Make the light dance",
]

for sentence in tests:
    print("\nUser:", sentence)
    print("PiPilot:", interpret_command(sentence))
