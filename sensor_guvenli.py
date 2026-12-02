import time
import random
import paho.mqtt.client as mqtt

broker = "localhost"
port = 8883
topic = "sera/sicaklik"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set("Sensor_Kullanicisi", "sensor123")
client.tls_set(ca_certs="sertifikalar/ca.crt")
client.connect(broker, port)

print("guvenli sensor baslatildi, sifreli veri gonderiliyor...")

try:
    while True:
        sicaklik = random.randint(23, 25)
        client.publish(topic, str(sicaklik))
        print(f"gonderilen sicaklik (tls): {sicaklik} c")
        time.sleep(2)
except KeyboardInterrupt:
    print("sensor durduruldu.")
    client.disconnect()