# IoT (MQTT) Veri Manipülasyonu Saldırısı ve TLS/ACL ile Sıkılaştırma

Bu proje, donanım gerektirmeden sanal bir **Akıllı Sera Sıcaklık Kontrol Sistemi** üzerinden **MQTT** protokolündeki temel güvenlik zafiyetlerini (Kırmızı Takım) ve bu zafiyetlere karşı **TLS şifrelemesi + ACL yetkilendirmesi** ile geliştirilen savunma mekanizmalarını (Mavi Takım) uygulamalı olarak göstermektedir.

## 🎯 Proje Senaryosu
Sistemde iki temel IoT cihazı bir MQTT Broker (Eclipse Mosquitto) üzerinden haberleşir:
* **Sensör (Publisher):** Her 2 saniyede bir `sera/sicaklik` konusuna normal sıcaklık verisi (23°C - 25°C) gönderir.
* **Klima (Subscriber):** Gelen veriyi dinler. Sıcaklık 30°C altındaysa sistem normal çalışır; 30°C ve üzerine çıkarsa acil durum alarmı vererek soğutma/kapatma işlemini tetikler.

## 🛠️ Kullanılan Teknolojiler ve Araçlar
* **Python 3** & **`paho-mqtt`**: Sanal sensör, klima ve saldırgan simülasyonları
* **Eclipse Mosquitto**: MQTT Broker sunucusu
* **OpenSSL**: Yerel Sertifika Otoritesi (CA) ve TLS sunucu sertifikalarının üretimi
* **Wireshark**: Ağ paket analizi (Düz metin vs. TLS şifreli trafik karşılaştırması)

## 📂 Proje Yapısı
```text
iot_guvenlik/
├── guvensiz.conf          # Şifresiz ve anonim girişe açık (1883) broker ayarı
├── guvenli.conf           # TLS (8883), şifre ve ACL aktif broker ayarı
├── acl_kurallari.txt      # Cihaz bazlı okuma/yazma (read/write) yetki kuralları
├── sensor.py              # Güvensiz sensör simülasyonu
├── klima.py               # Güvensiz klima simülasyonu
├── saldirgan.py           # Sahte 90°C verisi enjekte eden saldırı scripti
├── sensor_guvenli.py      # TLS ve kullanıcı doğrulamalı sensör
├── klima_guvenli.py       # TLS ve kullanıcı doğrulamalı klima
├── saldirgan_test.py      # Güvenli sisteme yetkisiz erişim denemesi
└── sertifikalar/          # OpenSSL ile üretilen sertifikalar (yerelde üretilir)
```

## ⚙️ Kurulum
1. [Eclipse Mosquitto](https://mosquitto.org/download/) kurulumunu yapın ve arka plan servisini durdurun.
2. Python MQTT kütüphanesini yükleyin:
```bash
pip install paho-mqtt
```

---

## 🔴 1. Aşama: Kırmızı Takım (Güvensiz Sistem & Saldırı)
Varsayılan olarak `1883` portunda şifresiz ve kimlik doğrulamasız çalışan sisteme yetkisiz erişim sağlanır.

Farklı terminallerde sırayla çalıştırın:
```bash
# 1. Güvensiz broker'ı başlat
mosquitto -c guvensiz.conf -v

# 2. Klima ve sensörü başlat
python klima.py
python sensor.py

# 3. Veri manipülasyonu saldırısını gerçekleştir
python saldirgan.py
```
**Sonuç:** Saldırgan hiçbir doğrulamaya takılmadan `90°C` sahte verisini sisteme enjekte eder ve klimada sahte aşırı ısınma alarmı tetiklenir.

---

## 🔵 2. Aşama: Mavi Takım (TLS & ACL ile Savunma)
Sistemi korumak için anonim erişim kapatılır, şifreli `8883` portuna geçilir ve en az yetki prensibi (Least Privilege) uygulanır.

### 1. Kullanıcıların Oluşturulması
```bash
mosquitto_passwd -c -b sifreler.txt Sensor_Kullanicisi sensor123
mosquitto_passwd -b sifreler.txt Klima_Kullanicisi klima123
```

### 2. ACL (Erişim Kontrolü) Kuralları
`acl_kurallari.txt` ile sensöre sadece yazma (`write`), klimaya ise sadece okuma (`read`) yetkisi verilir. Böylece klima kimlik bilgileri ele geçirilse dahi sisteme sahte veri basılamaz.

### 3. OpenSSL ile TLS Sertifikalarının Üretilmesi
```bash
mkdir sertifikalar && cd sertifikalar
openssl req -new -x509 -days 365 -nodes -out ca.crt -keyout ca.key -subj "//CN=SeraCA"
openssl req -new -nodes -out server.csr -keyout server.key -subj "//CN=localhost"
echo "subjectAltName=DNS:localhost,IP:127.0.0.1" > san.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365 -extfile san.ext
```

### 4. Güvenli Sistemin Test Edilmesi
```bash
# 1. Güvenli broker'ı başlat
mosquitto -c guvenli.conf -v

# 2. Güvenli klima ve sensörü başlat
python klima_guvenli.py
python sensor_guvenli.py

# 3. Saldırganı tekrar dene
python saldirgan_test.py
```
**Sonuç:** Sunucu saldırganın bağlantısını `Not authorized` yanıtıyla reddeder; sistem güvenli şekilde çalışmaya devam eder.

---

## 🔍 Wireshark Ağ Trafiği Analizi

### Şifresiz Trafik (Port 1883 - Plain Text)
Ağ dinlendiğinde konu (`sera/sicaklik`) ve sıcaklık verisi açık metin olarak okunabilmektedir.
<!-- ![Wireshark Güvensiz Trafik](gorseller/wireshark_guvensiz.png) -->

### TLS Şifreli Trafik (Port 8883 - Encrypted)
TLS aktif edildiğinde trafik `TLSv1.2 Application Data` olarak şifrelenir ve ağ dinlense dahi veri içeriği okunamaz.
<!-- ![Wireshark Güvenli Trafik](gorseller/wireshark_guvenli.png) -->