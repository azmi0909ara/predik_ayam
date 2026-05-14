import streamlit as st
import pandas as pd
import plotly.express as px
from prophet import Prophet

st.title("🔮 Prediksi Stok Ayam")

# =====================================
# LOAD DATASET
# =====================================

df = pd.read_csv(
    "dataset_stok_ayam.csv",
    sep=';'
)

# =====================================
# MAPPING BULAN INDONESIA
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
# AMBIL FILTER DASHBOARD
# =====================================

tanggal_awal = st.session_state.get(
    'tanggal_awal',
    df['Tanggal'].min()
)

tanggal_akhir = st.session_state.get(
    'tanggal_akhir',
    df['Tanggal'].max()
)

# =====================================
# FILTER DATASET
# =====================================

filtered_df = df[
    (df['Tanggal'] >= pd.to_datetime(tanggal_awal)) &
    (df['Tanggal'] <= pd.to_datetime(tanggal_akhir))
]

# =====================================
# PILIH KATEGORI
# =====================================

kategori = st.selectbox(
    "🐔 Pilih Kategori Ayam",
    [
        "besar",
        "sedang",
        "kecil"
    ]
)

# =====================================
# MAPPING KOLOM
# =====================================

mapping_kategori = {
    "besar": "Est. Ayam Besar",
    "sedang": "Est. Ayam Sedang",
    "kecil": "Est. Ayam Kecil"
}

kolom = mapping_kategori[kategori]

# =====================================
# PILIH TIPE PREDIKSI
# =====================================

tipe_prediksi = st.selectbox(
    "📅 Pilih Tipe Prediksi",
    [
        "Harian",
        "Mingguan",
        "Bulanan"
    ]
)

# =====================================
# MENENTUKAN PERIOD & FREQUENCY
# =====================================

if tipe_prediksi == "Harian":

    jumlah = st.slider(
        "Jumlah Hari Prediksi",
        1,
        365,
        30
    )

    periods = jumlah
    freq = 'D'

elif tipe_prediksi == "Mingguan":

    jumlah = st.slider(
        "Jumlah Minggu Prediksi",
        1,
        52,
        4
    )

    periods = jumlah
    freq = 'W'

else:

    jumlah = st.slider(
        "Jumlah Bulan Prediksi",
        1,
        24,
        6
    )

    periods = jumlah
    freq = 'ME'

# =====================================
# DATA UNTUK PROPHET
# =====================================

data = filtered_df[
    ['Tanggal', kolom]
].copy()

data.columns = ['ds', 'y']

# =====================================
# VALIDASI DATA
# =====================================

if len(data) < 10:

    st.error(
        "❌ Data terlalu sedikit untuk forecasting"
    )

    st.stop()

# =====================================
# MODEL PROPHET
# =====================================

model = Prophet(
    daily_seasonality=True,
    weekly_seasonality=True,
    yearly_seasonality=True
)

# =====================================
# TRAIN MODEL
# =====================================

model.fit(data)

# =====================================
# FUTURE DATAFRAME
# =====================================

future = model.make_future_dataframe(
    periods=periods,
    freq=freq
)

# =====================================
# FORECAST
# =====================================

forecast = model.predict(future)

# =====================================
# AMBIL DATA PENTING
# =====================================

hasil = forecast[
    [
        'ds',
        'yhat',
        'yhat_lower',
        'yhat_upper'
    ]
]

# =====================================
# RENAME KOLOM
# =====================================

hasil.columns = [
    'Tanggal',
    'Prediksi',
    'Batas Bawah',
    'Batas Atas'
]

# =====================================
# CONVERT INTEGER
# =====================================

hasil['Prediksi'] = (
    hasil['Prediksi']
    .round()
    .astype(int)
)

hasil['Batas Bawah'] = (
    hasil['Batas Bawah']
    .round()
    .astype(int)
)

hasil['Batas Atas'] = (
    hasil['Batas Atas']
    .round()
    .astype(int)
)

# =====================================
# HINDARI NILAI NEGATIF
# =====================================

hasil['Prediksi'] = (
    hasil['Prediksi']
    .clip(lower=0)
)

hasil['Batas Bawah'] = (
    hasil['Batas Bawah']
    .clip(lower=0)
)

hasil['Batas Atas'] = (
    hasil['Batas Atas']
    .clip(lower=0)
)

# =====================================
# AMBIL HASIL PREDIKSI SAJA
# =====================================

hasil_prediksi = hasil.tail(periods)

# =====================================
# KPI
# =====================================

st.subheader(
    f"📌 Prediksi Ayam {kategori.capitalize()}"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Rata-rata Prediksi",
    int(
        hasil_prediksi['Prediksi'].mean()
    )
)

col2.metric(
    "Prediksi Tertinggi",
    int(
        hasil_prediksi['Prediksi'].max()
    )
)

col3.metric(
    "Prediksi Terendah",
    int(
        hasil_prediksi['Prediksi'].min()
    )
)

st.divider()

# =====================================
# GRAFIK PREDIKSI
# =====================================

fig = px.line(
    hasil,
    x='Tanggal',
    y='Prediksi',
    title=f'Forecast Ayam {kategori.capitalize()}'
)

# Batas atas
fig.add_scatter(
    x=hasil['Tanggal'],
    y=hasil['Batas Atas'],
    mode='lines',
    name='Batas Atas'
)

# Batas bawah
fig.add_scatter(
    x=hasil['Tanggal'],
    y=hasil['Batas Bawah'],
    mode='lines',
    name='Batas Bawah'
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =====================================
# HASIL PREDIKSI
# =====================================

st.subheader("📁 Hasil Prediksi")

st.dataframe(
    hasil_prediksi,
    use_container_width=True
)

# =====================================
# DOWNLOAD CSV
# =====================================

csv = hasil_prediksi.to_csv(
    index=False
).encode('utf-8')

st.download_button(
    label="⬇️ Download Hasil Prediksi",
    data=csv,
    file_name=f'prediksi_{kategori}.csv',
    mime='text/csv'
)

# =====================================
# WARNING STOK
# =====================================

if hasil_prediksi['Prediksi'].min() < 100:

    st.warning(
        "⚠️ Prediksi stok rendah"
    )

else:

    st.success(
        "✅ Prediksi stok aman"
    )

# =====================================
# INFORMASI MODEL
# =====================================

st.info(f"""
📅 Data Training

Tanggal Awal : {tanggal_awal}

Tanggal Akhir : {tanggal_akhir}

📊 Jumlah Data Training : {len(data)}

🐔 Kategori : {kategori.capitalize()}

📈 Tipe Prediksi : {tipe_prediksi}

🔮 Jumlah Prediksi : {jumlah}
""")