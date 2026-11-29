import streamlit as st
import csv
import io
import uuid


def tr_kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def sade(s):
    return tr_kucuk(s).translate(str.maketrans("çğıöşü", "cgiosu"))


st.title("Katılımcı Listesi")
st.write("Lütfen katılımcı CSV dosyanızı yükleyin.")
dosya = st.file_uploader("Katılımcı dosyasını yükleyin", type=["csv"])

if dosya is not None:
    try:
        icerik = dosya.getvalue().decode("utf-8-sig")
    except UnicodeDecodeError:
        st.error("Dosyayı UTF-8 CSV olarak kaydedin.")
        st.stop()

    ilk_satir = icerik.split("\n")[0]
    ayirici = ";" if ";" in ilk_satir else ","
    okuyucu = csv.DictReader(io.StringIO(icerik), delimiter=ayirici)

    if not {"name", "email"} <= set(okuyucu.fieldnames or []):
        st.error("CSV'de 'name' ve 'email' sütunları olmalı.")
        st.stop()

    gorulen = {}
    gecerli = []

    for satir_no, katilimci in enumerate(okuyucu, start=2):
        isim = " ".join((katilimci["name"] or "").split())
        email = (katilimci["email"] or "").strip().lower()

        if not isim:
            st.warning(f"Satır {satir_no}: boş isim")
        elif not email:
            st.warning(
                f"Satır {satir_no}: e-posta yok, sertifika hazırlanmayacak: {isim}"
            )
        else:
            epostalar = gorulen.setdefault(sade(isim), set())

            if email in epostalar:
                st.warning(f"Satır {satir_no}: tekrar eden kayıt: {isim}")
            else:
                epostalar.add(email)
                st.write("İsim:", isim)
                st.write("Email:", email or "-")
                kimlik = (
                    uuid.uuid5(uuid.NAMESPACE_URL, sade(isim) + "|" + email)
                    .hex[:10]
                    .upper()
                )
                gecerli.append({"id": kimlik, "name": isim, "email": email})

        st.divider()

    st.success(f"{len(gecerli)} kişiye sertifika hazırlanacak.")
    st.dataframe(gecerli)

    for kisi in gecerli:
        st.write("Sertifika:", kisi["name"])
