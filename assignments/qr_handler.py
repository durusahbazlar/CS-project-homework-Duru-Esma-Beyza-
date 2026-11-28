import os
import qrcode
from reportlab.pdfgen import canvas

def create_qr(certificate_id,participant_name):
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

yol = create_qr("METU-IEEE-2026-001", "Esma Yıldız")
deneme_pdf = canvas.Canvas("test_sertifika.pdf")
deneme_pdf.drawString(100, 750, "Sertifika QR Testi")
add_qr_to_pdf(deneme_pdf, yol)
deneme_pdf.save()

print("PDF olusturuldu!")