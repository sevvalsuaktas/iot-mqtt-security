# IoT (MQTT) Veri Manipülasyonu Saldırısı, Mini IDS ve TLS/ACL ile Sıkılaştırma

Bu proje, donanım gerektirmeden sanal bir **Akıllı Sera Sıcaklık Kontrol Sistemi** üzerinden **MQTT** protokolündeki temel güvenlik zafiyetlerini (Kırmızı Takım) ve bu zafiyetlere karşı **Mini IDS (Anomali/DoS Tespiti) + TLS şifrelemesi + ACL yetkilendirmesi** ile geliştirilen savunma mekanizmalarını (Mavi Takım) canlı bir kontrol paneli üzerinden uygulamalı olarak göstermektedir.

## 🎯 Proje Senaryosu
Sistemde iki temel IoT cihazı bir MQTT Broker (Eclipse Mosquitto) üzerinden haberleşir:
- **Sensör (Publisher):** Her 2 saniyede bir `sera/sicaklik` konusuna normal sıcaklık verisi (23°C - 25°C) gönderir.
- **Klima & İzleme Paneli (Subscriber + Mini IDS):** Gelen veriyi canlı grafikte gösterir. Sıcaklık 30°C altındaysa sistem normal çalışır; 30°C ve üzerine çıkarsa acil durum alarmı tetiklenir. Aynı zamanda ani sıcaklık sıçramalarını (fiziksel anomali) ve aşırı mesaj trafiğini (DoS/Flooding) gerçek zamanlı olarak tespit edip loglar.

## 🛠️ Kullanılan Teknolojiler ve Araçlar
- **Python 3** & **`paho-mqtt`**: Sanal sensör, klima ve saldırı simülasyonları
- **Streamlit** & **Pandas**: Canlı sıcaklık grafiği ve Mini IDS güvenlik uyarı paneli (`dashboard.py`)
- **Eclipse Mosquitto**: MQTT Broker sunucusu
- **OpenSSL**: Yerel Sertifika Otoritesi (CA) ve TLS sunucu sertifikalarının üretimi
- **Wireshark**: Ağ paket analizi (Düz metin vs. TLS şifreli trafik karşılaştırması)

## 📂 Proje Yapısı
```text
iot_guvenlik/
├── guvensiz.conf              # Şifresiz ve anonim girişe açık (1883) broker ayarı
├── guvenli.conf               # TLS (8883), şifre ve ACL aktif broker ayarı
├── acl_kurallari.txt          # Cihaz bazlı okuma/yazma (read/write) yetki kuralları
├── dashboard.py               # Streamlit canlı izleme arayüzü ve Mini IDS
├── sensor.py                  # Güvensiz sensör simülasyonu
├── klima.py                   # Güvensiz klima simülasyonu (terminal)
├── saldirgan.py               # Sahte 90°C verisi enjekte eden veri manipülasyonu scripti
├── saldirgan_dos.py           # Sistemi sahte paketlerle boğan DoS / Flooding saldırısı
├── sensor_guvenli.py          # TLS ve kullanıcı doğrulamalı sensör
├── klima_guvenli.py           # TLS ve kullanıcı doğrulamalı klima (terminal)
├── saldirgan_test.py          # Güvenli sisteme yetkisiz erişim denemesi
├── saldirgan_bruteforce.py    # Şifre listesiyle kaba kuvvet (Brute-Force) saldırısı
├── saldirgan_ic_tehdit.py     # Çalıntı klima hesabıyla ACL yetki sınırını test eden iç tehdit senaryosu
└── sertifikalar/              # OpenSSL ile üretilen sertifikalar (yerelde üretilir)
```

## ⚙️ Kurulum
1. [Eclipse Mosquitto](https://mosquitto.org/download/) kurulumunu yapın ve arka plan servisini durdurun.
2. Gerekli Python kütüphanelerini yükleyin:
```bash
pip install paho-mqtt streamlit pandas
```

---

## 🔴 1. Aşama: Kırmızı Takım (Güvensiz Sistem, Saldırılar & Mini IDS)
Varsayılan olarak `1883` portunda şifresiz ve kimlik doğrulamasız çalışan sisteme çeşitli saldırılar gerçekleştirilir ve **Mini IDS** tepkileri canlı olarak izlenir.

Farklı terminallerde sırayla çalıştırın:
```bash
# 1. Güvensiz broker'ı başlat
mosquitto -c guvensiz.conf -v

# 2. Sensörü başlat
python sensor.py

# 3. Canlı Dashboard & Mini IDS arayüzünü başlat (sol menüden Güvensiz 1883 seçip bağlanın)
streamlit run dashboard.py

# 4. Saldırı 1: Veri manipülasyonu (90°C sahte veri)
python saldirgan.py

# 5. Saldırı 2: DoS / Flooding (kısa sürede yoğun sahte paket)
python saldirgan_dos.py
```
**Sonuç:** Saldırgan hiçbir doğrulamaya takılmadan sisteme sahte veri basarak klimayı alarma geçirir. Mini IDS paneli ise ani sıcaklık sıçramasını `[IDS - ANOMALI]` ve yoğun paket akışını `[IDS - DOS]` uyarısı olarak anlık yakalar.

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

### 4. Güvenli Sistemin ve Savunmanın Test Edilmesi
```bash
# 1. Güvenli broker'ı başlat
mosquitto -c guvenli.conf -v

# 2. Güvenli sensörü başlat (Dashboard sol menüden Güvenli TLS 8883 seçip bağlanın)
python sensor_guvenli.py

# 3. Yetkisiz erişim ve Brute-Force testi
python saldirgan_test.py
python saldirgan_bruteforce.py

# 4. İç Tehdit / ACL testi (klima şifresi ele geçirilse dahi yazma yetkisi engellenir)
python saldirgan_ic_tehdit.py
```
**Sonuç:** Sunucu yetkisiz bağlantıları ve kaba kuvvet denemelerini `Not authorized` yanıtıyla reddeder. `Klima_Kullanicisi` hesabıyla yapılan iç tehdit denemesinde ise giriş başarılı olsa bile ACL kuralları nedeniyle sahte `90°C` verisi sisteme yazılamaz.

---

## 🔍 Wireshark Ağ Trafiği Analizi

### Şifresiz Trafik (Port 1883 - Plain Text)
Ağ dinlendiğinde konu (`sera/sicaklik`) ve sıcaklık verisi açık metin olarak okunabilmektedir.
<!-- ![Wireshark Güvensiz Trafik](gorseller/wireshark_guvensiz.png) -->

### TLS Şifreli Trafik (Port 8883 - Encrypted)
TLS aktif edildiğinde trafik `TLSv1.2 Application Data` olarak şifrelenir ve ağ dinlense dahi veri içeriği okunamaz.
<!-- ![Wireshark Güvenli Trafik](gorseller/wireshark_guvenli.png) -->