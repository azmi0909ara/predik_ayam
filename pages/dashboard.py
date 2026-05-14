import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📊 Dashboard Stok Ayam")

# =====================================
# LOAD DATASET
# =====================================

df = pd.read_csv(
    "dataset_stok_ayam.csv",
    sep=';'
)

# =====================================
# MAPPING BULAN
# =====================================

bulan_map = {
    'Jan': 'Jan',
    'Feb': 'Feb',
    'Mar': 'Mar',
    'Apr': 'Apr',
    'Mei': 'May',
    'Jun': 'Jun',
    'Jul': 'Jul',
    'Agu': 'Aug',
    'Sep': 'Sep',
    'Okt': 'Oct',
    'Nov': 'Nov',
    'Des': 'Dec'
}

for indo, eng in bulan_map.items():

    df['Tanggal'] = df['Tanggal'].str.replace(
        indo,
        eng,
        regex=False
    )

# =====================================
# CONVERT DATETIME
# =====================================

df['Tanggal'] = pd.to_datetime(
    df['Tanggal'],
    format='%d %b %Y'
)

# =====================================
# TOTAL STOK
# =====================================

df['Total'] = (
    df['Est. Ayam Besar'] +
    df['Est. Ayam Sedang'] +
    df['Est. Ayam Kecil']
)

# =====================================
# FILTER TANGGAL
# =====================================

st.sidebar.header("🔍 Filter Tanggal")

tanggal_awal = st.sidebar.date_input(
    "Tanggal Awal",
    df['Tanggal'].min()
)

tanggal_akhir = st.sidebar.date_input(
    "Tanggal Akhir",
    df['Tanggal'].max()
)

# =====================================
# SIMPAN SESSION
# =====================================

st.session_state['tanggal_awal'] = tanggal_awal
st.session_state['tanggal_akhir'] = tanggal_akhir

# =====================================
# FILTER DATAFRAME
# =====================================

filtered_df = df[
    (df['Tanggal'] >= pd.to_datetime(tanggal_awal)) &
    (df['Tanggal'] <= pd.to_datetime(tanggal_akhir))
]

# =====================================
# KPI
# =====================================

st.subheader("📌 Ringkasan Stok")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Ayam Besar",
    int(filtered_df['Est. Ayam Besar'].sum())
)

col2.metric(
    "Ayam Sedang",
    int(filtered_df['Est. Ayam Sedang'].sum())
)

col3.metric(
    "Ayam Kecil",
    int(filtered_df['Est. Ayam Kecil'].sum())
)

col4.metric(
    "Total",
    int(filtered_df['Total'].sum())
)

st.divider()

# =====================================
# GRAFIK TOTAL
# =====================================

fig_total = px.line(
    filtered_df,
    x='Tanggal',
    y='Total',
    title='Trend Total Stok Ayam'
)

st.plotly_chart(
    fig_total,
    use_container_width=True
)

# =====================================
# GRAFIK BESAR
# =====================================

fig_besar = px.line(
    filtered_df,
    x='Tanggal',
    y='Est. Ayam Besar',
    title='Trend Ayam Besar'
)

st.plotly_chart(
    fig_besar,
    use_container_width=True
)

# =====================================
# GRAFIK SEDANG
# =====================================

fig_sedang = px.line(
    filtered_df,
    x='Tanggal',
    y='Est. Ayam Sedang',
    title='Trend Ayam Sedang'
)

st.plotly_chart(
    fig_sedang,
    use_container_width=True
)

# =====================================
# GRAFIK KECIL
# =====================================

fig_kecil = px.line(
    filtered_df,
    x='Tanggal',
    y='Est. Ayam Kecil',
    title='Trend Ayam Kecil'
)

st.plotly_chart(
    fig_kecil,
    use_container_width=True
)

# =====================================
# DATASET
# =====================================

st.subheader("📁 Dataset")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# =====================================
# DOWNLOAD
# =====================================

csv = filtered_df.to_csv(
    index=False
).encode('utf-8')

st.download_button(
    "⬇️ Download Dataset",
    csv,
    "dataset_stok_ayam.csv",
    "text/csv"
)

# =====================================
# STATISTIK
# =====================================

st.subheader("📌 Statistik Dataset")

st.dataframe(
    filtered_df.describe(),
    use_container_width=True
)

# =====================================
# INFO FILTER
# =====================================

st.info(f"""
Tanggal Awal : {tanggal_awal}

Tanggal Akhir : {tanggal_akhir}

Jumlah Data : {len(filtered_df)}
""")