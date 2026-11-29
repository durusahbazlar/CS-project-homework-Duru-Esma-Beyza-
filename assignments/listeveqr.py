import csv
import io
import json
import os
import uuid

import qrcode
import streamlit as st

VERITABANI = "certificates_db.json"
QR_KLASORU = "qr_codes"


def tr_kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def sade(s):
    return tr_kucuk(s).translate(str.maketrans("çğıöşü", "cgiosu"))


def kimlik_olustur(etkinlik, isim, email):
    anahtar = sade(etkinlik) + "|" + sade(isim) + "|" + email
    return "METU-IEEE-" + uuid.uuid5(uuid.NAMESPACE_URL, anahtar).hex[:10].upper()


def create_qr(certificate_id, participant_name, event_name):
    os.makedirs(QR_KLASORU, exist_ok=True)

    qr_content = (
        f"Sertifika No: {certificate_id}\n"
        f"Katilimci: {participant_name}\n"
        f"Etkinlik: {event_name}"
    )

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qr_content)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    file_path = f"{QR_KLASORU}/{certificate_id}.png"
    img.save(file_path)
    return file_path


def listeyi_temizle(okuyucu, etkinlik):
    gorulen = set()
    gecerli = []

    for satir_no, katilimci in enumerate(okuyucu, start=2):
        isim = " ".join((katilimci["name"] or "").split())
        email = (katilimci["email"] or "").strip().lower()

        if not isim:
            st.warning(f"Satır {satir_no}: boş isim")
        elif not email:
            st.warning(
                f"Satır {satir_no}: e-posta yok, sertifika hazırlanmayacak: {isim}"
            )
        elif (sade(isim), email) in gorulen:
            st.warning(f"Satır {satir_no}: tekrar eden kayıt: {isim}")
        else:
            gorulen.add((sade(isim), email))
            kimlik = kimlik_olustur(etkinlik, isim, email)
            gecerli.append({"id": kimlik, "name": isim, "email": email})

    return gecerli


def kaydet_ve_qr_uret(gecerli, etkinlik):
    veritabani = {}
    if os.path.exists(VERITABANI):
        with open(VERITABANI, "r", encoding="utf-8") as f:
            veritabani = json.load(f)

    for kisi in gecerli:
        qr_path = create_qr(kisi["id"], kisi["name"], etkinlik)
        veritabani[kisi["id"]] = {
            "name": kisi["name"],
            "email": kisi["email"],
            "event": etkinlik,
            "qr_path": qr_path,
        }

    with open(VERITABANI, "w", encoding="utf-8") as f:
        json.dump(veritabani, f, ensure_ascii=False, indent=4)


def sertifika_sorgula(certificate_id):
    if not os.path.exists(VERITABANI):
        return None
    with open(VERITABANI, "r", encoding="utf-8") as f:
        return json.load(f).get(certificate_id)


with st.sidebar:
    st.header("Sertifika Doğrulama")
    sorgu = st.text_input("Sertifika No").strip().upper()
    if sorgu:
        bilgi = sertifika_sorgula(sorgu)
        if bilgi:
            st.success(f"Geçerli sertifika: {bilgi['name']} ({bilgi['event']})")
        else:
            st.error(f"Geçersiz sertifika: {sorgu} kayıtlarda yok.")

st.title("Katılımcı Listesi")
etkinlik = " ".join(st.text_input("Etkinlik adı").split())
dosya = st.file_uploader("Katılımcı CSV dosyanızı yükleyin", type=["csv"])

if not etkinlik:
    st.info("Devam etmek için etkinlik adını girin.")
    st.stop()

if dosya is not None:
    try:
        icerik = dosya.getvalue().decode("utf-8-sig")
    except UnicodeDecodeError:
        st.error("Dosyayı UTF-8 CSV olarak kaydedin.")
        st.stop()

    ilk_satir = icerik.split("\n")[0]
    ayirici = ";" if ";" in ilk_satir else ","
    okuyucu = csv.DictReader(io.StringIO(icerik), delimiter=ayirici)

    if not {"name", "email"} <= set(okuyucu.fieldnames or []):
        st.error("CSV'de 'name' ve 'email' sütunları olmalı.")
        st.stop()

    gecerli = listeyi_temizle(okuyucu, etkinlik)

    st.success(f"{len(gecerli)} kişiye sertifika hazırlanacak.")
    st.dataframe(gecerli)

    if gecerli and st.button("Kaydet ve QR kodları oluştur"):
        kaydet_ve_qr_uret(gecerli, etkinlik)
        st.success(f"{len(gecerli)} QR kod '{QR_KLASORU}' klasörüne kaydedildi.")
