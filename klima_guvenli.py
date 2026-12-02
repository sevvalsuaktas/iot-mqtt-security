import paho.mqtt.client as mqtt

broker = "localhost"
port = 8883
topic = "sera/sicaklik"

def on_message(client, userdata, msg):
    sicaklik = int(msg.payload.decode())
    if sicaklik >= 30:
        print(f"[alarm] sicaklik: {sicaklik} c -> sistem asiri isindi, acil kapatiliyor!")
    else:
        print(f"[normal] sicaklik: {sicaklik} c -> sicaklik normal, klima kapali")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set("Klima_Kullanicisi", "klima123")
client.tls_set(ca_certs="sertifikalar/ca.crt")
client.on_message = on_message
client.connect(broker, port)
client.subscribe(topic)

print("guvenli klima dinlemede (tls)...")
client.loop_forever()