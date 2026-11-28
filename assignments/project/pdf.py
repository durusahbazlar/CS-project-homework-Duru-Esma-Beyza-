from fpdf import FPDF
import os 

pdf = FPDF(orientation="L", unit="mm", format="A4")
pdf.add_page()
pdf.set_auto_page_break(auto=False)
