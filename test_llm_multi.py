from llm_engine import interpret_command

tests = [
    "Allume le vert et mesure la température",
    "Éteins la LED",
    "Maintenant mets-la en bleu",
    "Vérifie tous les capteurs et allume le rouge",
]

for text in tests:
    print("\nUser:", text)
    print("PiPilot:", interpret_command(text))
