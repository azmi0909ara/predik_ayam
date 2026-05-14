import streamlit as st

st.set_page_config(
    page_title="Prediksi Stok Ayam",
    page_icon="🐔",
    layout="wide"
)

st.title("🐔 Sistem Prediksi Stok Ayam")

st.markdown("""
Aplikasi ini digunakan untuk memprediksi stok ayam:
- Ayam Besar
- Ayam Sedang
- Ayam Kecil

Menggunakan metode Prophet.
""")

st.success("Pilih menu di sidebar")