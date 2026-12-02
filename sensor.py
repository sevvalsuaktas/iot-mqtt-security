import time
import random
import paho.mqtt.client as mqtt

broker = "localhost"
port = 1883
topic = "sera/sicaklik"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(broker, port)

print("sensor baslatildi, veri gonderiliyor...")

try:
    while True:
        sicaklik = random.randint(23, 25)
        client.publish(topic, str(sicaklik))
        print(f"gonderilen sicaklik: {sicaklik} c")
        time.sleep(2)
except KeyboardInterrupt:
    print("sensor durduruldu.")
    client.disconnect()