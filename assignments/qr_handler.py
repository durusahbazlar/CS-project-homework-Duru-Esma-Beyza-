import json
import os
import random
import string
import qrcode
from reportlab.pdfgen import canvas


def generate_unique_id(existing_ids):
    characters = string.ascii_uppercase + string.digits
    while True:
        random_code = "".join(random.choices(characters, k=6))
        certificate_id = f"METU-IEEE-{random_code}"
        if certificate_id not in existing_ids:
            return certificate_id


def create_qr(certificate_id, participant_name, event_name):
    if not os.path.exists("qr_codes"):
        os.mkdir("qr_codes")

    qr_content = (
        f"Sertifika No: {certificate_id}\n"
        f"Katilimci: {participant_name}\n"
        f"Etkinlik: {event_name}"
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_content)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    file_path = f"qr_codes/{certificate_id}.png"
    img.save(file_path)
    return file_path


def add_qr_to_pdf(pdf, qr_path, x=420, y=80, size=90):
    pdf.drawImage(qr_path, x, y, width=size, height=size, preserveAspectRatio=True)


def generate_qrs_for_participants(participants, event_name):
    
    if os.path.exists("certificates_db.json"):
        with open("certificates_db.json", "r", encoding="utf-8") as f:
            database = json.load(f)
    else:
        database = {}

    generated_list = []

    for name in participants:
        clean_name = name.strip()
        if not clean_name:
            continue

        certificate_id = generate_unique_id(database)
        qr_path = create_qr(certificate_id, clean_name, event_name)

        database[certificate_id] = {
            "name": clean_name,
            "event": event_name,
            "qr_path": qr_path,
        }
        generated_list.append((clean_name, certificate_id, qr_path))

    with open("certificates_db.json", "w", encoding="utf-8") as f:
        json.dump(database, f, ensure_ascii=False, indent=4)

    return generated_list


def verify_certificate(certificate_id):
    if not os.path.exists("certificates_db.json"):
        print("Veritabani dosyasi bulunamadi!")
        return False

    with open("certificates_db.json", "r", encoding="utf-8") as f:
        database = json.load(f)

    if certificate_id in database:
        info = database[certificate_id]
        print(f"GECERLI SERTIFIKA -> {info['name']} ({info['event']})")
        return True
    else:
        print(f"GECERSIZ SERTIFIKA -> {certificate_id} kayitlarda yok!")
        return False


if __name__ == "__main__":
    ornek_katilimcilar = ["Esma Yıldız", "Duru Rüya", "Beyza Türkyılmaz"]
    etkinlik_adi = input("Etkinlik adini girin: ").strip()

    sonuclar = generate_qrs_for_participants(ornek_katilimcilar, etkinlik_adi)
    print(f"{len(sonuclar)} kisi icin QR kod uretildi ve veritabanina eklendi.")

    
    if sonuclar:
        ilk_id = sonuclar[0][1]
        verify_certificate(ilk_id)
    verify_certificate("METU-IEEE-KL89NH")