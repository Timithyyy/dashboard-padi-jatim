import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import pydeck as pdk
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# ---------------------------------------------------------------------------
# KONFIGURASI HALAMAN & TEMA GELAP MODERN
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SIPADI JATIM — Klasterisasi Padi Jawa Timur",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .stApp {
        background: radial-gradient(circle at top right, #13281e 0%, #0a120e 60%);
        color: #e8f5e9;
    }
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1d16 0%, #0b1510 100%);
        border-right: 1px solid #1f3d2e;
    }
    section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
        color: #81c784 !important;
        font-weight: 700;
    }
    /* Custom Slider Warna Hijau */
    div[data-baseweb="slider"] div[role="slider"] {
        background-color: #2ecc71 !important;
        box-shadow: 0 0 10px rgba(46, 204, 113, 0.6);
    }
    div[data-baseweb="slider"] > div > div > div {
        background: linear-gradient(90deg, #27ae60, #2ecc71) !important;
    }
    /* Custom Multiselect Dropdown */
    div[data-baseweb="select"] > div {
        background-color: #14261d !important;
        border: 1px solid #2a523d !important;
        border-radius: 10px !important;
        color: #e8f5e9 !important;
    }
    ul[data-baseweb="menu"] {
        background-color: #12211a !important;
        border: 1px solid #2e6f40 !important;
    }
    /* Kartu Info Sidebar */
    .sidebar-box {
        background: rgba(24, 46, 35, 0.65);
        border: 1px solid #28523d;
        border-radius: 12px;
        padding: 14px 16px;
        margin-top: 14px;
        font-size: 13px;
        color: #c8e6c9;
        line-height: 1.5;
    }
    /* Header Banner */
    .main-header {
        background: linear-gradient(135deg, #142e21 0%, #1d4431 100%);
        border: 1px solid #2e6f40;
        border-radius: 16px;
        padding: 24px 30px;
        margin-bottom: 24px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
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
    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(145deg, #13241c, #0f1c16);
        border: 1px solid #264d39;
        border-radius: 14px;
        padding: 18px 22px;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
        margin-bottom: 12px;
    }
    .kpi-title {
        color: #81c784;
        font-size: 12.5px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }
    .kpi-value {
        color: #ffffff;
        font-size: 26px;
        font-weight: 700;
    }
    /* Recommendation Cards */
    .rec-card {
        background: linear-gradient(145deg, #13241c, #0f1c16);
        border-left: 4px solid #2ecc71;
        border-top: 1px solid #264d39;
        border-right: 1px solid #264d39;
        border-bottom: 1px solid #264d39;
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 14px;
        height: 100%;
    }
    .rec-card h4 {
        color: #81c784;
        margin: 0 0 8px 0;
        font-size: 15.5px;
        font-weight: 700;
    }
    .rec-card p {
        color: #dcedc8;
        margin: 0;
        font-size: 13.5px;
        line-height: 1.55;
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
with st.sidebar:
    st.markdown("### 🌾 SIPADI JATIM")
    st.caption("Sistem Pemetaan & Klasterisasi Padi")
    st.divider()
    st.subheader("⚙️ Pengaturan Klaster")
    n_clusters = st.slider("Jumlah Klaster (K-Means)", min_value=2, max_value=4, value=3)
    selected_wilayah = st.multiselect(
        "Filter Wilayah Kabupaten/Kota",
        options=df["Kabupaten/Kota"].tolist(),
        default=[],
        placeholder="Semua wilayah (38 Kab/Kota)"
    )
    st.markdown("""
    <div class="sidebar-box">
        <b>📌 Panduan Interaksi:</b><br/>
        • Geser <b>Jumlah Klaster</b> untuk mengubah pengelompokan K-Means.<br/>
        • Gunakan <b>drag & scroll</b> pada peta 3D untuk memutar sudut pandang.<br/>
        • Arahkan kursor ke batang peta untuk detail angka produksi.
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# PROSES CLUSTERING (STANDARD SCALER + K-MEANS)
# ---------------------------------------------------------------------------
features = ["Luas Panen (Ha)", "Produktivitas (Ku/Ha)", "Produksi (Ton)"]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df[features])

kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
df["Cluster_ID"] = kmeans.fit_predict(X_scaled)

cluster_order = (
    df.groupby("Cluster_ID")["Produksi (Ton)"]
    .mean()
    .sort_values(ascending=False)
    .index.tolist()
)

label_names = {
    0: "Klaster 1 - Sentra Produksi Utama",
    1: "Klaster 2 - Produktivitas Menengah",
    2: "Klaster 3 - Perkotaan / Pengembangan",
    3: "Klaster 4 - Wilayah Terbatas"
}
color_map_rgb = {
    0: [46, 204, 113, 215],
    1: [241, 196, 15, 215],
    2: [52, 152, 219, 215],
    3: [231, 76, 60, 215]
}
hex_map = {
    "Klaster 1 - Sentra Produksi Utama": "#2ecc71",
    "Klaster 2 - Produktivitas Menengah": "#f1c40f",
    "Klaster 3 - Perkotaan / Pengembangan": "#3498db",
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
    <h1>🌾 SIPADI JATIM — Klasterisasi Produktivitas Padi Jawa Timur</h1>
    <p>Pemetaan spasial 3D dan analisis pengelompokan wilayah Kabupaten/Kota berbasis algoritma K-Means Clustering</p>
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
        paper_bgcolor="#112019",
        plot_bgcolor="#0c1611",
        font_color="#e8f5e9",
        margin=dict(b=115, t=50, l=50, r=20),
        legend=dict(
            title=None,
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5
        ),
        height=480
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
        <h4>🟡 Klaster 2: Produktivitas Menengah</h4>
        <p>Wilayah dengan lahan menengah namun tingkat produktivitas per hektar tinggi (seperti Madiun, Sidoarjo, Malang). 
        Fokus kebijakan: perlindungan lahan pertanian pangan berkelanjutan (LP2B) dari alih fungsi lahan.</p>
    </div>
    """, unsafe_allow_html=True)

with r3:
    st.markdown("""
    <div class="rec-card">
        <h4>🔵 Klaster 3: Perkotaan & Pengembangan</h4>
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
