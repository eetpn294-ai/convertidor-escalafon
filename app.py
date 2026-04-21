import streamlit as st
import pdfplumber
import pandas as pd
import re
from io import BytesIO

st.set_page_config(page_title="Escalafón a Excel", layout="wide")

st.title("📄➡️📊 Escalafones 294 a Excel")
st.write("Subí un PDF de escalafón y descargá Orden + Documento.")

# ==============================
# PROCESAMIENTO
# ==============================

def procesar_pdf(file):
    filas = []

    with pdfplumber.open(file) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if not texto:
                continue

            lineas = texto.split("\n")

            for linea in lineas:
                linea = linea.strip()

                # Detecta: Orden + Nombre + DNI
                match = re.match(r"^(\d+)\s+.+?\s+(\d{7,8})", linea)

                if match:
                    orden = match.group(1)
                    dni = match.group(2)

                    filas.append([orden, dni])

    return filas


# ==============================
# DATAFRAME
# ==============================

def generar_dataframe(filas):
    return pd.DataFrame(filas, columns=["Orden", "Documento"])


def convertir_a_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name="Escalafón")
    return output.getvalue()


# ==============================
# INTERFAZ
# ==============================

uploaded_file = st.file_uploader("Arrastrá tu PDF acá", type=["pdf"])

if uploaded_file:
    st.success("PDF cargado correctamente ✅")

    if st.button("Procesar PDF"):
        with st.spinner("Procesando..."):
            filas = procesar_pdf(uploaded_file)

            if not filas:
                st.error("No se detectaron datos válidos")
            else:
                df = generar_dataframe(filas)
                excel_bytes = convertir_a_excel(df)

                st.success(f"Archivo generado correctamente 🎉 ({len(df)} registros)")

                st.download_button(
                    label="📥 Descargar Excel",
                    data=excel_bytes,
                    file_name="escalafon_preceptor.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

                st.dataframe(df.head(20))