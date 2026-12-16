import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import pydeck as pdk
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# ---------------------------------------------------------------------------
# KONFIGURASI HALAMAN & TEMA GELAP
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Klasterisasi Produktivitas Padi Jawa Timur",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background-color: #0d1712;
        color: #e8f5e9;
    }
    section[data-testid="stSidebar"] {
        background-color: #111f18;
        border-right: 1px solid #1e382b;
    }
    .main-header {
        background: linear-gradient(135deg, #132a1e 0%, #1b3d2b 100%);
        border: 1px solid #2e6f40;
        border-radius: 14px;
        padding: 22px 28px;
        margin-bottom: 22px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 28px;
        font-weight: 700;
        margin: 0 0 6px 0;
    }
    .main-header p {
        color: #a5d6a7;
        font-size: 14.5px;
        margin: 0;
    }
    .kpi-card {
        background-color: #12211a;
        border: 1px solid #264d39;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        margin-bottom: 12px;
    }
    .kpi-title {
        color: #81c784;
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }
    .kpi-value {
        color: #ffffff;
        font-size: 26px;
        font-weight: 700;
    }
    .rec-card {
        background-color: #12211a;
        border-left: 4px solid #4caf50;
        border-top: 1px solid #264d39;
        border-right: 1px solid #264d39;
        border-bottom: 1px solid #264d39;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }
    .rec-card h4 {
        color: #81c784;
        margin: 0 0 8px 0;
        font-size: 16px;
    }
    .rec-card p {
        color: #dcedc8;
        margin: 0;
        font-size: 14px;
        line-height: 1.5;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# DATA KABUPATEN/KOTA JAWA TIMUR (38 WILAYAH)
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    data = [
        ("Kab. Pacitan", 15420, 54.10, 83422, -8.1945, 111.1022),
        ("Kab. Ponorogo", 58910, 61.20, 360529, -7.8686, 111.4620),
        ("Kab. Trenggalek", 19840, 57.80, 114675, -8.0864, 111.7111),
        ("Kab. Tulungagung", 31250, 60.45, 188906, -8.0667, 111.9000),
        ("Kab. Blitar", 41200, 58.90, 242668, -8.0954, 112.1609),
        ("Kab. Kediri", 45600, 60.15, 274284, -7.8167, 112.0167),
        ("Kab. Malang", 48900, 62.30, 304647, -8.1333, 112.5667),
        ("Kab. Lumajang", 42300, 57.40, 242802, -8.1335, 113.2246),
        ("Kab. Jember", 118500, 58.75, 696188, -8.1724, 113.6995),
        ("Kab. Banyuwangi", 89400, 61.80, 552492, -8.2192, 114.3691),
        ("Kab. Bondowoso", 44100, 56.20, 247842, -7.9135, 113.8214),
        ("Kab. Situbondo", 34800, 57.10, 198708, -7.7063, 114.0095),
        ("Kab. Probolinggo", 43500, 55.90, 243165, -7.8667, 113.3167),
        ("Kab. Pasuruan", 51200, 59.80, 306176, -7.6453, 112.9075),
        ("Kab. Sidoarjo", 24600, 63.10, 155226, -7.4478, 112.7183),
        ("Kab. Mojokerto", 41800, 61.40, 256652, -7.5500, 112.4333),
        ("Kab. Jombang", 52400, 62.05, 325142, -7.5468, 112.2331),
        ("Kab. Nganjuk", 68900, 61.90, 426491, -7.6051, 111.9035),
        ("Kab. Madiun", 57300, 62.45, 357839, -7.6298, 111.5239),
        ("Kab. Magetan", 43200, 61.10, 263952, -7.6447, 111.3592),
        ("Kab. Ngawi", 112400, 63.50, 713740, -7.4045, 111.4464),
        ("Kab. Bojonegoro", 138600, 59.60, 826056, -7.1502, 111.8817),
        ("Kab. Tuban", 84500, 58.30, 492635, -6.8976, 112.0649),
        ("Kab. Lamongan", 142300, 61.75, 878703, -7.1167, 112.4167),
        ("Kab. Gresik", 46800, 60.20, 281736, -7.1539, 112.6561),
        ("Kab. Bangkalan", 38400, 51.40, 197376, -7.0455, 112.7351),
        ("Kab. Sampang", 36900, 49.80, 183762, -7.1872, 113.2394),
        ("Kab. Pamekasan", 25400, 50.60, 128524, -7.1568, 113.4746),
        ("Kab. Sumenep", 33200, 52.10, 172972, -7.0167, 113.8667),
        ("Kota Kediri", 1850, 62.80, 11618, -7.8167, 112.0114),
        ("Kota Blitar", 920, 61.50, 5658, -8.0983, 112.1681),
        ("Kota Malang", 1140, 63.20, 7205, -7.9797, 112.6304),
        ("Kota Probolinggo", 2150, 60.90, 13094, -7.7543, 113.2159),
        ("Kota Pasuruan", 1480, 61.70, 9132, -7.6453, 112.9075),
        ("Kota Mojokerto", 780, 62.10, 4844, -7.4705, 112.4341),
        ("Kota Madiun", 1320, 63.40, 8369, -7.6298, 111.5239),
        ("Kota Surabaya", 1640, 61.90, 10152, -7.2575, 112.7521),
        ("Kota Batu", 860, 62.40, 5366, -7.8671, 112.5239),
    ]
    df = pd.DataFrame(
        data,
        columns=["Kabupaten/Kota", "Luas Panen (Ha)", "Produktivitas (Ku/Ha)", "Produksi (Ton)", "Lat", "Lon"]
    )
    return df

df = load_data()

# ---------------------------------------------------------------------------
# SIDEBAR FILTER & PARAMETER KLASTER
# ---------------------------------------------------------------------------
st.sidebar.header("⚙️ Pengaturan Klasterisasi")
n_clusters = st.sidebar.slider("Jumlah Klaster (K-Means)", min_value=2, max_value=4, value=3)
selected_wilayah = st.sidebar.multiselect(
    "Filter Kabupaten/Kota (Kosong = Semua)",
    options=df["Kabupaten/Kota"].tolist(),
    default=[]
)

# ---------------------------------------------------------------------------
# PROSES CLUSTERING (STANDARD SCALER + K-MEANS)
# ---------------------------------------------------------------------------
features = ["Luas Panen (Ha)", "Produktivitas (Ku/Ha)", "Produksi (Ton)"]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df[features])

kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
df["Cluster_ID"] = kmeans.fit_predict(X_scaled)

# Urutkan label klaster berdasarkan rata-rata produksi dari tertinggi ke terendah
cluster_order = (
    df.groupby("Cluster_ID")["Produksi (Ton)"]
    .mean()
    .sort_values(ascending=False)
    .index.tolist()
)

label_names = {
    0: "Klaster 1 - Sentra Produksi Utama",
    1: "Klaster 2 - Produktivitas Menengah/Intensif",
    2: "Klaster 3 - Wilayah Perkotaan / Potensi Pengembangan",
    3: "Klaster 4 - Wilayah Terbatas"
}
color_map_rgb = {
    0: [46, 204, 113, 210],   # Hijau terang
    1: [241, 196, 15, 210],   # Kuning emas
    2: [52, 152, 219, 210],   # Biru
    3: [231, 76, 60, 210]     # Merah
}
hex_map = {
    "Klaster 1 - Sentra Produksi Utama": "#2ecc71",
    "Klaster 2 - Produktivitas Menengah/Intensif": "#f1c40f",
    "Klaster 3 - Wilayah Perkotaan / Potensi Pengembangan": "#3498db",
    "Klaster 4 - Wilayah Terbatas": "#e74c3c"
}

rank_map = {cid: idx for idx, cid in enumerate(cluster_order)}
df["Rank"] = df["Cluster_ID"].map(rank_map)
df["Kategori Klaster"] = df["Rank"].map(label_names)
df["Color"] = df["Rank"].map(color_map_rgb)

df_view = df[df["Kabupaten/Kota"].isin(selected_wilayah)] if selected_wilayah else df.copy()

# ---------------------------------------------------------------------------
# HEADER & KPI UTAMA
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🌾 Dashboard Klasterisasi Produktivitas Padi Jawa Timur</h1>
    <p>Pemetaan spasial 3D dan pengelompokan wilayah Kabupaten/Kota menggunakan algoritma K-Means Clustering</p>
</div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Wilayah</div>
        <div class="kpi-value">{len(df_view)} Kab/Kota</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Luas Panen</div>
        <div class="kpi-value">{df_view['Luas Panen (Ha)'].sum():,.0f} Ha</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Rata-rata Produktivitas</div>
        <div class="kpi-value">{df_view['Produktivitas (Ku/Ha)'].mean():.2f} Ku/Ha</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Produksi Padi</div>
        <div class="kpi-value">{df_view['Produksi (Ton)'].sum():,.0f} Ton</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# PETA 3D SPASIAL & SCATTER PLOT KLASTER
# ---------------------------------------------------------------------------
st.subheader("🗺️ Peta 3D Sebaran Produksi & Klaster Wilayah")
col_map, col_chart = st.columns([1.2, 1])

with col_map:
    df_map = df_view.copy()
    df_map["Produksi"] = df_map["Produksi (Ton)"]
    df_map["Produktivitas"] = df_map["Produktivitas (Ku/Ha)"]
    df_map["Luas_Panen"] = df_map["Luas Panen (Ha)"]

    layer = pdk.Layer(
        "ColumnLayer",
        data=df_map,
        get_position=["Lon", "Lat"],
        get_elevation="Produksi",
        elevation_scale=0.08,
        radius=4500,
        get_fill_color="Color",
        pickable=True,
        auto_highlight=True,
    )
    view_state = pdk.ViewState(
        latitude=-7.75,
        longitude=112.75,
        zoom=7.1,
        pitch=45,
        bearing=10
    )
    r = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip={
            "html": "<b>{Kabupaten/Kota}</b><br/>"
                    "Kategori: {Kategori Klaster}<br/>"
                    "Produksi: {Produksi} Ton<br/>"
                    "Produktivitas: {Produktivitas} Ku/Ha<br/>"
                    "Luas Panen: {Luas_Panen} Ha",
            "style": {"backgroundColor": "#132a1e", "color": "white"}
        }
    )
    st.pydeck_chart(r, use_container_width=True)

with col_chart:
    fig = px.scatter(
        df_view,
        x="Luas Panen (Ha)",
        y="Produktivitas (Ku/Ha)",
        size="Produksi (Ton)",
        color="Kategori Klaster",
        color_discrete_map=hex_map,
        hover_name="Kabupaten/Kota",
        title="Sebaran Luas Panen vs Produktivitas per Klaster"
    )
    fig.update_layout(
        paper_bgcolor="#12211a",
        plot_bgcolor="#0d1712",
        font_color="#e8f5e9",
        legend=dict(orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5),
        height=470
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------------
# REKOMENDASI KEBIJAKAN & TABEL DATA
# ---------------------------------------------------------------------------
st.subheader("💡 Rekomendasi Strategis Berdasarkan Karakteristik Klaster")
r1, r2, r3 = st.columns(3)

with r1:
    st.markdown("""
    <div class="rec-card">
        <h4>🟢 Klaster 1: Sentra Produksi Utama</h4>
        <p>Wilayah dengan luas panen dan total produksi terbesar (seperti Lamongan, Bojonegoro, Ngawi, Jember). 
        Fokus kebijakan: menjaga ketersediaan pupuk bersubsidi, modernisasi alat pascapanen, dan stabilisasi harga gabah.</p>
    </div>
    """, unsafe_allow_html=True)

with r2:
    st.markdown("""
    <div class="rec-card">
        <h4>🟡 Klaster 2: Produktivitas Menengah/Intensif</h4>
        <p>Wilayah dengan lahan menengah namun tingkat produktivitas per hektar tinggi (seperti Madiun, Sidoarjo, Malang). 
        Fokus kebijakan: perlindungan lahan pertanian pangan berkelanjutan (LP2B) dari alih fungsi lahan.</p>
    </div>
    """, unsafe_allow_html=True)

with r3:
    st.markdown("""
    <div class="rec-card">
        <h4>🔵 Klaster 3: Perkotaan & Potensi Pengembangan</h4>
        <p>Wilayah perkotaan berlahan sempit atau wilayah dengan produktivitas di bawah rata-rata (Madura). 
        Fokus kebijakan: perbaikan jaringan irigasi, benih unggul tahan kekeringan, dan intensifikasi pertanian urban.</p>
    </div>
    """, unsafe_allow_html=True)

st.subheader("📋 Tabel Hasil Klasterisasi Kabupaten/Kota")
st.dataframe(
    df_view[["Kabupaten/Kota", "Kategori Klaster", "Luas Panen (Ha)", "Produktivitas (Ku/Ha)", "Produksi (Ton)"]]
    .sort_values(by="Produksi (Ton)", ascending=False),
    use_container_width=True,
    hide_index=True
)
