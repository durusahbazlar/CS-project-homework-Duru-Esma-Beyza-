import csv
import io
import json
import os
import uuid
import zipfile

import qrcode
import streamlit as st
from fpdf import FPDF

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI = os.path.join(KLASOR, "certificates_db.json")
QR_KLASORU = os.path.join(KLASOR, "qr_codes")
PDF_KLASORU = os.path.join(KLASOR, "sertifikalar")

SABLON = os.path.join(KLASOR, "sertifika_sablon.png")
FONT = os.path.join(KLASOR, "DejaVuSans.ttf")
FONT_KALIN = os.path.join(KLASOR, "DejaVuSans-Bold.ttf")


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


def sertifika_yap(katilimci_adi, qr_dosya_yolu, cikti_pdf_yolu):
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    pdf.image(SABLON, x=0, y=0, w=297, h=210)

    pdf.add_font("DejaVu", style="", fname=FONT)
    pdf.add_font("DejaVu", style="B", fname=FONT_KALIN)
    pdf.set_text_color(12, 65, 145)

    boyut = 28 if len(katilimci_adi) >= 14 else 30
    pdf.set_font("DejaVu", style="B", size=boyut)
    # Çok uzun isimler sayfaya sığana kadar küçültülür
    while pdf.get_string_width(katilimci_adi) > 250 and boyut > 12:
        boyut -= 1
        pdf.set_font_size(boyut)

    pdf.set_y(100)
    pdf.cell(w=0, h=14, text=katilimci_adi, align="C")
    pdf.image(qr_dosya_yolu, x=172, y=138, w=34)
    pdf.output(cikti_pdf_yolu)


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


def sertifikalari_olustur(gecerli, etkinlik):
    os.makedirs(PDF_KLASORU, exist_ok=True)
    veritabani = {}
    if os.path.exists(VERITABANI):
        with open(VERITABANI, "r", encoding="utf-8") as f:
            veritabani = json.load(f)

    for kisi in gecerli:
        qr_path = create_qr(kisi["id"], kisi["name"], etkinlik)
        pdf_path = os.path.join(PDF_KLASORU, f"{kisi['id']}.pdf")
        sertifika_yap(kisi["name"], qr_path, pdf_path)
        veritabani[kisi["id"]] = {
            "name": kisi["name"],
            "email": kisi["email"],
            "event": etkinlik,
            "qr_path": os.path.relpath(qr_path, KLASOR),
            "pdf_path": os.path.relpath(pdf_path, KLASOR),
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

    eksik = [
        os.path.basename(y) for y in (SABLON, FONT, FONT_KALIN) if not os.path.exists(y)
    ]
    if eksik:
        st.error(f"Şu dosyalar '{KLASOR}' klasöründe yok: {', '.join(eksik)}")
        st.stop()

    if gecerli and st.button("Sertifikaları oluştur"):
        sertifikalari_olustur(gecerli, etkinlik)

        arsiv = io.BytesIO()
        with zipfile.ZipFile(arsiv, "w") as z:
            for kisi in gecerli:
                ad = f"{kisi['id']}.pdf"
                z.write(os.path.join(PDF_KLASORU, ad), ad)

        st.success(f"{len(gecerli)} sertifika oluşturuldu.")
        st.download_button(
            "Sertifikaları indir (ZIP)",
            arsiv.getvalue(),
            file_name="sertifikalar.zip",
            mime="application/zip",
        )
