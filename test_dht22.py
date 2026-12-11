
import time
import board
import adafruit_dht

# DHT22 connected to GPIO4
dht = adafruit_dht.DHT22(
    board.D4,
    use_pulseio=False
)

print("PiPilot - DHT22 Test")
print("--------------------")

try:
    for i in range(10):
        try:
            temperature = dht.temperature
            humidity = dht.humidity

            print(f"Temperature: {temperature:.1f} °C")
            print(f"Humidity: {humidity:.1f} %")
            print("--------------------")

        except RuntimeError as error:
            print("Reading error, retrying:", error)

        time.sleep(2)

finally:
    dht.exit()
    print("DHT22 test finished.")
