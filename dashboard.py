import time
import threading
from collections import deque
import pandas as pd
import streamlit as st
import paho.mqtt.client as mqtt

st.set_page_config(page_title="IoT Sera Guvenlik Merkezi", layout="wide")

# arka plan mqtt verilerini tutan ortak bellek
@st.cache_resource
def get_state():
    return {
        "lock": threading.Lock(),
        "client": None,
        "bagli_mod": None,
        "sicakliklar": deque(maxlen=40),
        "zamanlar": deque(maxlen=40),
        "mesaj_zamanlari": deque(maxlen=100),
        "son_sicaklik": None,
        "ids_loglari": deque(maxlen=15),
    }

state = get_state()

def on_message(client, userdata, msg):
    simdi = time.time()
    saat_str = time.strftime("%H:%M:%S")
    try:
        yeni_sicaklik = int(msg.payload.decode())
    except ValueError:
        return

    with state["lock"]:
        # 1. dos / flooding tespiti (son 3 saniyede 10'dan fazla mesaj)
        state["mesaj_zamanlari"].append(simdi)
        son_3_sn = [t for t in state["mesaj_zamanlari"] if simdi - t <= 3]
        if len(son_3_sn) > 10:
            log = f"[{saat_str}] [IDS - DOS] asiri mesaj trafigi tespit edildi! ({len(son_3_sn)} msg / 3sn)"
            if not state["ids_loglari"] or "DOS" not in state["ids_loglari"][0]:
                state["ids_loglari"].appendleft(log)

        # 2. fiziksel anomali tespiti (tek adimda 15 dereceden fazla sicrama)
        if state["son_sicaklik"] is not None:
            fark = abs(yeni_sicaklik - state["son_sicaklik"])
            if fark >= 15:
                log = f"[{saat_str}] [IDS - ANOMALI] ani sicaklik sicramasi ({state['son_sicaklik']}C -> {yeni_sicaklik}C)! veri manipulasyonu suphesi."
                state["ids_loglari"].appendleft(log)

        state["son_sicaklik"] = yeni_sicaklik
        state["sicakliklar"].append(yeni_sicaklik)
        state["zamanlar"].append(saat_str)

def baglan(mod):
    if state["client"] is not None:
        try:
            state["client"].loop_stop()
            state["client"].disconnect()
        except Exception:
            pass

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = on_message

    if mod == "Güvenli (TLS 8883)":
        client.username_pw_set("Klima_Kullanicisi", "klima123")
        client.tls_set(ca_certs="sertifikalar/ca.crt")
        port = 8883
    else:
        port = 1883

    client.connect("localhost", port)
    client.subscribe("sera/sicaklik")
    client.loop_start()

    state["client"] = client
    state["bagli_mod"] = mod

# --- arayuz ---
st.title("Akıllı Sera IoT Güvenlik ve İzleme Paneli (Mini IDS)")

with st.sidebar:
    st.header("Bağlantı Ayarları")
    secilen_mod = st.radio("Broker Modu:", ["Güvensiz (Port 1883)", "Güvenli (TLS 8883)"])
    if st.button("Sisteme Bağlan / Yenile"):
        try:
            baglan(secilen_mod)
            st.success(f"bağlandı: {secilen_mod}")
        except Exception as e:
            st.error(f"bağlantı hatası: {e}")

    if st.button("Logları ve Grafiği Temizle"):
        with state["lock"]:
            state["sicakliklar"].clear()
            state["zamanlar"].clear()
            state["ids_loglari"].clear()
            state["son_sicaklik"] = None

    canli_izle = st.checkbox("Canlı Akışı Aç", value=True)

with state["lock"]:
    son_deger = state["son_sicaklik"]
    df = pd.DataFrame({"Zaman": list(state["zamanlar"]), "Sıcaklık (°C)": list(state["sicakliklar"])})
    loglar = list(state["ids_loglari"])

col1, col2, col3 = st.columns(3)
col1.metric("Aktif Mod", state["bagli_mod"] or "Bağlı Değil")
col2.metric("Anlık Sıcaklık", f"{son_deger} °C" if son_deger is not None else "-")

if son_deger is not None and son_deger >= 30:
    col3.error("ALARM: Aşırı ısınma! Acil kapatılıyor!")
elif son_deger is not None:
    col3.success("NORMAL: Sıcaklık ideal, klima kapalı.")
else:
    col3.info("Sensör verisi bekleniyor...")

sol, sag = st.columns([2, 1])

with sol:
    st.subheader("Canlı Sıcaklık Grafiği")
    if not df.empty:
        st.line_chart(df.set_index("Zaman"))
    else:
        st.write("henuz veri gelmedi...")

with sag:
    st.subheader("Mini IDS Güvenlik Uyarıları")
    if loglar:
        for l in loglar:
            st.warning(l)
    else:
        st.success("aktif bir saldiri veya anomali yok.")

if canli_izle and state["bagli_mod"] is not None:
    time.sleep(1)
    st.rerun()