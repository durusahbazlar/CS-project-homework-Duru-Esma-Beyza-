import streamlit as st
import csv
import io

st.title("Katılımcı Listesi")

st.write("Lütfen katılımcı CSV dosyanızı yükleyin.")

dosya = st.file_uploader(
    "Katılımcı dosyasını yükleyin", type=["csv"]
)

if dosya is not None:
    icerik = dosya.getvalue().decode("utf-8-sig")

    okuyucu = csv.DictReader(io.StringIO(icerik))

    for katilimci in okuyucu:
        if not katilimci["name"].strip():
            st.warning("Boş isim bulundu!")
        else:
            st.write("İsim:", katilimci["name"])
            st.write("E-posta:", katilimci["email"])
        st.divider()