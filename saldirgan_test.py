import paho.mqtt.client as mqtt

broker = "localhost"
port = 8883
topic = "sera/sicaklik"

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("baglanti basarili!")
        client.publish(topic, "90")
    else:
        print(f"saldiri engellendi! sunucu yaniti: {reason_code}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.tls_set(ca_certs="sertifikalar/ca.crt")

try:
    client.connect(broker, port)
    client.loop_start()
    import time
    time.sleep(2)
    client.loop_stop()
except Exception as e:
    print(f"baglanti reddedildi: {e}")