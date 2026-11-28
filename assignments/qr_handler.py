import qrcode


def create_qr(certificate_id):
    file_name = f"{certificate_id}.png"
    qr = qrcode.make(certificate_id)
    qr.save(file_name)
    return file_name


yol = create_qr("METU-IEEE-2026-001")
print("Olusturulan dosya:", yol)