import qrcode

data = "METU-IEEE-2026-001"
qr = qrcode.make(data)
qr.save("test_qr.png")

print("QR kod olusturuldu")