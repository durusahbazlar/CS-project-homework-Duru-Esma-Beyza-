import os
import qrcode
from reportlab.pdfgen import canvas

def create_qr(certificate_id):
    if not os.path.exists("qr_codes"):
        os.mkdir("qr_codes")

    file_path = f"qr_codes/{certificate_id}.png"
    qr = qrcode.make(certificate_id)
    qr.save(file_path)
    return file_path


def add_qr_to_pdf(pdf, qr_path, x=420, y=80, size=90):
    pdf.drawImage(qr_path, x, y, width=size, height=size)

yol = create_qr("METU-IEEE-2026-001")
deneme_pdf = canvas.Canvas("test_sertifika.pdf")
deneme_pdf.drawString(100, 750, "METU IEEE - Sertifika QR Testi")
add_qr_to_pdf(deneme_pdf, yol)
deneme_pdf.save()

print("PDF olusturuldu!")