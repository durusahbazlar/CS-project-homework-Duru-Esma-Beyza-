from fpdf import FPDF
import os 
def sertifika_yap(katilimci_adi, qr_dosya_yolu, cikti_pdf_yolu):
    dosya_yolu= os.path.abspath(__file__)
    klasor= os.path.dirname(dosya_yolu)
    arkaplan_yolu= os.path.join(klasor,"sertifika_sablon.png")
    qr_dosya_yolu= os.path.join(klasor,"ornek_qr.png")
    normalFont_yolu= os.path.join(klasor,"DejaVuSans.ttf")
    boldFont_yolu= os.path.join(klasor,"DejaVuSans-Bold.ttf")


    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)

    pdf.image(arkaplan_yolu,x=0,y=0,w=297,h=210)

    pdf.add_font("DejaVu", style="", fname=normalFont_yolu)
    pdf.add_font("DejaVu", style="B", fname=boldFont_yolu)



    pdf.set_text_color(12, 65, 145)
    if len(katilimci_adi)>=14:
        pdf.set_font("DejaVu", style="B", size=28)
    else:
        pdf.set_font("DejaVu", style="B", size=30)
    pdf.set_y(100)
    pdf.cell(w=0, h=14, text=f"{katilimci_adi}'na", align="C")

    pdf.image(qr_dosya_yolu, x=172, y=138, w=34)

    pdf.output(os.path.join(klasor, cikti_pdf_yolu))

if __name__ == "__main__":
  sertifika_yap("Duru Rüya Şahbazlar", "ornek_qr.png", "test.pdf")