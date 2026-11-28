import json 
import os
import qrcode
from reportlab.pdfgen import canvas

def create_qr(certificate_id,participant_name,):
    if not os.path.exists("qr_codes"):
        os.mkdir("qr_codes") 
        
    qr_content = (
        f"Sertifika No: {certificate_id}\n"
        f"Katilimci: {participant_name}\n"
        f"Etkinlik: METU IEEE "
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

def generate_qrs_for_participants(participants):
    database = {}
    generated_list = []

    for i, name in enumerate(participants, start=1):
        certificate_id = f"METU-IEEE-2026-{i:03d}"
        qr_path = create_qr(certificate_id, name)

        database[certificate_id] = {
            "name": name,
            "event": "METU IEEE",
            "qr_path": qr_path,   

        }
        generated_list.append((name, certificate_id, qr_path))

    with open("certificates_db.json", "w", encoding="utf-8") as f :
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
    # ornek isim listesi
    ornek_katilimcilar = ["Esma Yldız", "Duru Rüya", "Beyza Türkyılmaz"]

    sonuclar = generate_qrs_for_participants(ornek_katilimcilar)
    print(f"{len(sonuclar)} kisi icin QR kod uretildi ve veritabanina kaydedildi.")

    # Veritabani dogrulama testi
    verify_certificate("METU-IEEE-2026-001")
    verify_certificate("METU-IEEE-2026-999")


