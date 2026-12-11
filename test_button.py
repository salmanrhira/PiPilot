from gpiozero import Button
from time import sleep

button = Button(23, pull_up=False, bounce_time=0.15)

print("Test bouton GPIO23")
print("Appuie et relache le bouton...")

try:
    while True:
        if button.is_pressed:
            print("BOUTON PRESSE")
            sleep(0.3)
        else:
            print("Bouton relache")
            sleep(0.3)

except KeyboardInterrupt:
    button.close()
    print("Fin du test")
