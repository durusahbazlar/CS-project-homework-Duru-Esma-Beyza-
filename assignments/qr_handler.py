import os
import qrcode


def create_qr(certificate_id):
    if not os.path.exists("qr_codes"):
        os.mkdir("qr_codes")

    file_path = f"qr_codes/{certificate_id}.png"
    qr = qrcode.make(certificate_id)
    qr.save(file_path)
    return file_path


yol = create_qr("METU-IEEE-2026-001")
print("Olusturulan dosya:", yol)
