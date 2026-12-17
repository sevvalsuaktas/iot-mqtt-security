import time
import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set("Klima_Kullanicisi", "klima123")
client.tls_set(ca_certs="sertifikalar/ca.crt")
client.connect("localhost", 8883)
client.loop_start()

print("klima hesabi ile giris yapildi! sahte 90C verisi basiliyor...")
client.publish("sera/sicaklik", "90")
time.sleep(1)

print("mesaj gonderildi ama ACL (sadece okuma yetkisi) yuzunden broker bunu reddetti.")
client.loop_stop()
client.disconnect()