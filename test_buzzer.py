from gpiozero import Buzzer
from time import sleep

buzzer = Buzzer(24)

print("BUZZER TEST")

for i in range(5):
    print("BEEP", i + 1)
    buzzer.on()
    sleep(0.5)
    buzzer.off()
    sleep(0.5)

buzzer.close()
print("TEST FINISHED")
