import paho.mqtt.client as mqtt

broker = "localhost"
port = 1883
topic = "sera/sicaklik"

def on_message(client, userdata, msg):
    sicaklik = int(msg.payload.decode())
    if sicaklik >= 30:
        print(f"[alarm] sicaklik: {sicaklik} c -> sistem asiri isindi, acil kapatiliyor!")
    else:
        print(f"[normal] sicaklik: {sicaklik} c -> sicaklik normal, klima kapali")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(broker, port)
client.subscribe(topic)

print("klima dinlemede...")
client.loop_forever()