import streamlit as st
import pandas as pd
import random
from datetime import datetime
import barcode
from barcode.writer import ImageWriter
import io
from PIL import Image

# 1. INICJALIZACJA BAZY DANYCH
if "packages" not in st.session_state:
    st.session_state.packages = []

if "couriers" not in st.session_state:
    st.session_state.couriers = ["Jan Nowak", "Tomasz Lis", "Michał Kaczmarek"]

def generate_barcode(package_id):
    try:
        code128 = barcode.get('code128', str(package_id), writer=ImageWriter())
        fp = io.BytesIO()
        code128.write(fp)
        fp.seek(0)
        return Image.open(fp)
    except:
        return None

def simulate_email_notification(to_email, subject, body):
    st.toast(f"📧 Wysłano do: {to_email}", icon="✉️")

# GŁÓWNY INTERFEJS
st.set_page_config(page_title="CourierOS 2.6", layout="wide")
st.title("📦 CourierOS 2.6 - System Logistyczny (Gabaryty i Wymiary)")

role = st.sidebar.selectbox("Rola użytkownika:", ["Nadawca", "Kurier", "Koordynator"])

# ==========================================
# ROLA: NADAWCA
# ==========================================
if role == "Nadawca":
    st.header("👤 Panel Nadawcy")
    tab1, tab2 = st.tabs(["Nowe Zlecenie", "Historia i Listy"])

    with tab1:
        with st.form("new_pkg"):
            st.subheader("1. Dane Nadawcy")
            col1, col2 = st.columns(2)
            s_name = col1.text_input("Imię i Nazwisko / Firma")
            s_phone = col2.text_input("Telefon Nadawcy")
            s_email = col2.text_input("E-mail Nadawcy")
            
            st.caption("Adres odbioru przesyłki:")
            col_s_adr1, col_s_adr2, col_s_adr3 = st.columns([2, 1, 2])
            s_street = col_s_adr1.text_input("Ulica i numer (Nadawca)", placeholder="np. Marszałkowska 10/2")
            s_zip = col_s_adr2.text_input("Kod pocztowy (Nadawca)", placeholder="00-001")
            s_city = col_s_adr3.text_input("Miejscowość (Nadawca)", placeholder="Warszawa")

            st.subheader("2. Dane Odbiorcy")
            col3, col4 = st.columns(2)
            r_name = col3.text_input("Imię i Nazwisko Odbiorcy")
            r_phone = col4.text_input("Telefon Odbiorcy")
            r_email = col4.text_input("E-mail Odbiorcy")
            
            st.caption("Adres doręczenia przesyłki:")
            col_r_adr1, col_r_adr2, col_r_adr3 = st.columns([2, 1, 2])
            r_street = col_r_adr1.text_input("Ulica i numer (Odbiorca)", placeholder="np. Piotrkowska 99")
            r_zip = col_r_adr2.text_input("Kod pocztowy (Odbiorca)", placeholder="90-004")
            r_city = col_r_adr3.text_input("Miejscowość (Odbiorca)", placeholder="Łódź")

            st.subheader("3. Specyfikacja Przesyłki i Wymiary")
            col_w1, col_w2, col_w3 = st.columns(3)
            weight = col_w1.number_input("Waga całkowita (kg)", min_value=0.1, value=1.0, step=0.1)
            qty = col_w2.number_input("Ilość paczek (szt)", min_value=1, value=1, step=1)
            mode = col_w3.selectbox("Tryb wysyłki", ["Standard", "Express", "Superexpress"])
            
            # NOWOŚĆ: POLA Z WYMIARAMI PACZKI
            st.caption("Wymiary pojedynczego opakowania (w centymetrach):")
            col_dim1, col_dim2, col_dim3 = st.columns(3)
            length = col_dim1.number_input("Długość (cm)", min_value=1, value=30, step=1)
            width = col_dim2.number_input("Szerokość (cm)", min_value=1, value=20, step=1)
            height = col_dim3.number_input("Wysokość (cm)", min_value=1, value=15, step=1)
            
            p_date = st.date_input("Data odbioru przez kuriera")
            
            if st.form_submit_button("Zarejestruj i wygeneruj list"):
                if all([s_name, s_street, s_zip, s_city, r_name, r_street, r_zip, r_city, s_phone, r_phone]):
                    pkg_id = "".join([str(random.randint(0, 9)) for _ in range(11)])
                    
                    # Obliczanie objętości w litrach dla celów statystycznych koordynatora
                    volume_l = round((length * width * height) / 1000, 2)
                    
                    new_pkg = {
                        "id": pkg_id, 
                        "s_name": s_name, "s_email": s_email, "s_phone": s_phone,
                        "s_street": s_street, "s_zip": s_zip, "s_city": s_city,
                        "r_name": r_name, "r_email": r_email, "r_phone": r_phone,
                        "r_street": r_street, "r_zip": r_zip, "r_city": r_city,
                        "weight": weight, "qty": qty, "mode": mode,
                        "length": length, "width": width, "height": height, "volume": volume_l,
                        "status": "Oczekuje na przypisanie", "courier": "Brak", "p_date": str(p_date)
                    }
                    st.session_state.packages.append(new_pkg)
                    st.success(f"Zarejestrowano! Nr: {pkg_id} (Objętość: {volume_l} L)")
                    simulate_email_notification(s_email, "Potwierdzenie", "Paczka w systemie.")
                else:
                    st.error("Wypełnij wszystkie dane adresowe i numery telefonów!")

    with tab2:
        if not st.session_state.packages:
            st.info("Brak zarejestrowanych przesyłek.")
        for p in st.session_state.packages:
            with st.expander(f"Paczka {p['id']} - {p['mode']} - {p['status']}"):
                st.markdown(f"""
                **NADAWCA:** {p['s_name']} | Tel: {p['s_phone']}  
                * Adres odbioru: {p['s_street']}, {p['s_zip']} {p['s_city']}
                
                **ODBIORCA:** {p['r_name']} | Tel: {p['r_phone']}  
                * Adres doręczenia: {p['r_street']}, {p['r_zip']} {p['r_city']}
                ---
                📐 **WYMIARY:** {p['length']} x {p['width']} x {p['height']} cm | Objętość: **{p['volume']} L** ⚖️ **PARAMETRY:** Waga: {p['weight']} kg | Ilość: {p['qty']} szt | Tryb: **{p['mode']}**
                """)
                bar_img = generate_barcode(p['id'])
                if bar_img: st.image(bar_img, width=300)

# ==========================================
# ROLA: KURIER
# ==========================================
elif role == "Kurier":
    curr_courier = st.selectbox("Zaloguj jako:", st.session_state.couriers)
    my_pkgs = [p for p in st.session_state.packages if p['courier'] == curr_courier]
    
    if not my_pkgs:
        st.info("Brak przypisanych paczek.")
    else:
        for p in my_pkgs:
            with st.expander(f"📦 {p['id']} [{p['mode']}] - {p['r_city']} ({p['r_name']})"):
                st.write(f"📍 **ODBIÓR OD:** {p['s_name']} (Tel: {p['s_phone']})")
                st.caption(f"Adres: {p['s_street']}, {p['s_zip']} {p['s_city']}")
                
                st.write(f"📍 **DOSTAWA DO:** {p['r_name']} (Tel: {p['r_phone']})")
                st.caption(f"Adres: {p['r_street']}, {p['r_zip']} {p['r_city']}")
                
                st.write(f"📐 **WYMIARY:** {p['length']}x{p['width']}x{p['height']} cm | ⚖️ **WAGA:** {p['weight']} kg | 📦 **ILOŚĆ:** {p['qty']} szt")
                
                status = st.selectbox("Status:", ["Przypisana", "Odebrana", "W dostawie", "Doręczona"], key=p['id'])
                if st.button("Aktualizuj", key="btn_"+p['id']):
                    p['status'] = status
                    if status == "Doręczona":
                        simulate_email_notification(p['s_email'], "Doręczono", "Twoja paczka dotarła.")
                    st.rerun()

# ==========================================
# ROLA: KOORDYNATOR
# ==========================================
elif role == "Koordynator":
    st.header("👔 Zarządzanie Operacyjne")
    if st.session_state.packages:
        df = pd.DataFrame(st.session_state.packages)
        
        # Koordynator widzi teraz dokładne wymiary i łączną objętość, by zaplanować przestrzeń na aucie
        st.dataframe(df[[
            'id', 'mode', 'weight', 'qty', 
            'length', 'width', 'height', 'volume',
            'r_city', 'status', 'courier'
        ]])
        
        st.subheader("🎯 Przypisz Kuriera")
        unassigned = [p['id'] for p in st.session_state.packages if p['courier'] == "Brak"]
        if unassigned:
            c1, c2, c3 = st.columns(3)
            p_id = c1.selectbox("Paczka:", unassigned)
            c_name = c2.selectbox("Kurier:", st.session_state.couriers)
            if c3.button("Zatwierdź"):
                for p in st.session_state.packages:
                    if p['id'] == p_id:
                        p['courier'] = c_name
                        p['status'] = "Przypisana"
                        st.rerun()
    else:
        st.info("Brak paczek w systemie.")
