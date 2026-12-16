import streamlit as st
import pandas as pd
import plotly.express as px
import pydeck as pdk

# ---------------------------------------------------------------------------
# KONFIGURASI HALAMAN & TEMA GELAP MODERN
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SIPADI JATIM — Klasterisasi Padi Jawa Timur 2025",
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
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1d16 0%, #0b1510 100%);
        border-right: 1px solid #1f3d2e;
    }
    section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
        color: #81c784 !important;
        font-weight: 700;
    }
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
# KOORDINAT SPASIAL KABUPATEN/KOTA JAWA TIMUR (UNTUK PETA 3D)
# ---------------------------------------------------------------------------
COORDINATES = {
    "Pacitan": (-8.1945, 111.1022),
    "Ponorogo": (-7.8686, 111.4620),
    "Trenggalek": (-8.0864, 111.7111),
    "Tulungagung": (-8.0667, 111.9000),
    "Blitar": (-8.0954, 112.1609),
    "Kediri": (-7.8167, 112.0167),
    "Malang": (-8.1333, 112.5667),
    "Lumajang": (-8.1335, 113.2246),
    "Jember": (-8.1724, 113.6995),
    "Banyuwangi": (-8.2192, 114.3691),
    "Bondowoso": (-7.9135, 113.8214),
    "Situbondo": (-7.7063, 114.0095),
    "Probolinggo": (-7.8667, 113.3167),
    "Pasuruan": (-7.6453, 112.9075),
    "Sidoarjo": (-7.4478, 112.7183),
    "Mojokerto": (-7.5500, 112.4333),
    "Jombang": (-7.5468, 112.2331),
    "Nganjuk": (-7.6051, 111.9035),
    "Madiun": (-7.6298, 111.5239),
    "Magetan": (-7.6447, 111.3592),
    "Ngawi": (-7.4045, 111.4464),
    "Bojonegoro": (-7.1502, 111.8817),
    "Tuban": (-6.8976, 112.0649),
    "Lamongan": (-7.1167, 112.4167),
    "Gresik": (-7.1539, 112.6561),
    "Bangkalan": (-7.0455, 112.7351),
    "Sampang": (-7.1872, 113.2394),
    "Pamekasan": (-7.1568, 113.4746),
    "Sumenep": (-7.0167, 113.8667),
    "Kota Kediri": (-7.8167, 112.0114),
    "Kota Blitar": (-8.0983, 112.1681),
    "Kota Malang": (-7.9797, 112.6304),
    "Kota Probolinggo": (-7.7543, 113.2159),
    "Kota Pasuruan": (-7.6453, 112.9075),
    "Kota Mojokerto": (-7.4705, 112.4341),
    "Kota Madiun": (-7.6298, 111.5239),
    "Kota Surabaya": (-7.2575, 112.7521),
    "Kota Batu": (-7.8671, 112.5239),
}

# ---------------------------------------------------------------------------
# MEMBACA LANGSUNG FILE EXCEL DATASET ASLI
# ---------------------------------------------------------------------------
EXCEL_FILE = "Hasil_Clustering_Padi_Jawa_Timur_2025.xlsx"

@st.cache_data
def load_dataset():
    df_hasil = pd.read_excel(EXCEL_FILE, sheet_name="Hasil Clustering")
    df_ringkasan = pd.read_excel(EXCEL_FILE, sheet_name="Ringkasan Cluster")
    df_prod = pd.read_excel(EXCEL_FILE, sheet_name="Produktivitas Cluster")

    df_hasil["Lat"] = df_hasil["Kabupaten_Kota"].map(lambda x: COORDINATES.get(x, (-7.75, 112.75))[0])
    df_hasil["Lon"] = df_hasil["Kabupaten_Kota"].map(lambda x: COORDINATES.get(x, (-7.75, 112.75))[1])
    return df_hasil, df_ringkasan, df_prod

df, df_ringkasan, df_prod = load_dataset()

color_map_rgb = {
    "Produktivitas Tinggi": [46, 204, 113, 220],   # Hijau
    "Produktivitas Sedang": [241, 196, 15, 220],   # Kuning emas
    "Produktivitas Rendah": [231, 76, 60, 220],    # Merah koral
}
hex_map = {
    "Produktivitas Tinggi": "#2ecc71",
    "Produktivitas Sedang": "#f1c40f",
    "Produktivitas Rendah": "#e74c3c",
}
df["Color"] = df["Kategori"].map(color_map_rgb)

# ---------------------------------------------------------------------------
# SIDEBAR FILTER
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🌾 SIPADI JATIM 2025")
    st.caption(f"Sumber: `{EXCEL_FILE}`")
    st.divider()
    st.subheader("⚙️ Filter Dataset")

    kategori_list = df["Kategori"].unique().tolist()
    selected_kategori = st.multiselect(
        "Filter Kategori Klaster",
        options=kategori_list,
        default=kategori_list
    )
    selected_wilayah = st.multiselect(
        "Filter Kabupaten/Kota (Kosong = Semua)",
        options=df["Kabupaten_Kota"].tolist(),
        default=[],
        placeholder="Semua wilayah (38 Kab/Kota)"
    )

    st.markdown("""
    <div class="sidebar-box">
        <b>📊 Pembagian Klaster Dataset:</b><br/>
        • <b>Hijau (17 Wil):</b> Produktivitas Tinggi (60,75 Ku/Ha)<br/>
        • <b>Kuning (11 Wil):</b> Produktivitas Sedang (57,98 Ku/Ha)<br/>
        • <b>Merah (10 Wil):</b> Produktivitas Rendah (51,56 Ku/Ha)
    </div>
    """, unsafe_allow_html=True)

df_view = df[df["Kategori"].isin(selected_kategori)].copy()
if selected_wilayah:
    df_view = df_view[df_view["Kabupaten_Kota"].isin(selected_wilayah)]

# ---------------------------------------------------------------------------
# HEADER & KPI UTAMA
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🌾 SIPADI JATIM — Klasterisasi Produktivitas Padi Jawa Timur 2025</h1>
    <p>Visualisasi spasial 3D, proyeksi PCA, dan ringkasan klaster langsung dari dataset Hasil_Clustering_Padi_Jawa_Timur_2025.xlsx</p>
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
        <div class="kpi-value">{df_view['Luas_Panen_ha'].sum():,.0f} Ha</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    avg_prod = df_view['Produktivitas_ku_ha'].mean() if len(df_view) > 0 else 0
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Rata-rata Produktivitas</div>
        <div class="kpi-value">{avg_prod:.2f} Ku/Ha</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Produksi (GKG)</div>
        <div class="kpi-value">{df_view['Produksi_ton_GKG'].sum():,.0f} Ton</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# PETA 3D SPASIAL & GRAFIK SEBARAN KLASTER / PCA
# ---------------------------------------------------------------------------
st.subheader("🗺️ Peta 3D Produksi & Sebaran Klaster Wilayah")
col_map, col_chart = st.columns([1.2, 1])

with col_map:
    layer = pdk.Layer(
        "ColumnLayer",
        data=df_view,
        get_position=["Lon", "Lat"],
        get_elevation="Produksi_ton_GKG",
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
            "html": "<b>{Kabupaten_Kota}</b><br/>"
                    "Kategori: {Kategori} (Cluster {Cluster})<br/>"
                    "Produksi GKG: {Produksi_ton_GKG} Ton<br/>"
                    "Produktivitas: {Produktivitas_ku_ha} Ku/Ha<br/>"
                    "Luas Panen: {Luas_Panen_ha} Ha",
            "style": {"backgroundColor": "#132a1e", "color": "white"}
        }
    )
    st.pydeck_chart(r, use_container_width=True)

with col_chart:
    tab_scatter, tab_pca = st.tabs(["📊 Luas Panen vs Produktivitas", "🧬 Proyeksi PCA1 vs PCA2"])

    with tab_scatter:
        fig1 = px.scatter(
            df_view,
            x="Luas_Panen_ha",
            y="Produktivitas_ku_ha",
            size="Produksi_ton_GKG",
            color="Kategori",
            color_discrete_map=hex_map,
            hover_name="Kabupaten_Kota",
            labels={
                "Luas_Panen_ha": "Luas Panen (Ha)",
                "Produktivitas_ku_ha": "Produktivitas (Ku/Ha)",
                "Produksi_ton_GKG": "Produksi (Ton GKG)"
            }
        )
        fig1.update_layout(
            paper_bgcolor="#112019",
            plot_bgcolor="#0c1611",
            font_color="#e8f5e9",
            margin=dict(b=95, t=30, l=50, r=20),
            legend=dict(title=None, orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5),
            height=430
        )
        st.plotly_chart(fig1, use_container_width=True)

    with tab_pca:
        fig2 = px.scatter(
            df_view,
            x="PCA1",
            y="PCA2",
            size="Produksi_ton_GKG",
            color="Kategori",
            color_discrete_map=hex_map,
            hover_name="Kabupaten_Kota",
            labels={"PCA1": "Principal Component 1 (PCA1)", "PCA2": "Principal Component 2 (PCA2)"}
        )
        fig2.update_layout(
            paper_bgcolor="#112019",
            plot_bgcolor="#0c1611",
            font_color="#e8f5e9",
            margin=dict(b=95, t=30, l=50, r=20),
            legend=dict(title=None, orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5),
            height=430
        )
        st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------------------------
# RINGKASAN CLUSTER & REKOMENDASI KEBIJAKAN
# ---------------------------------------------------------------------------
st.subheader("📈 Ringkasan Statistik per Cluster (Sheet: Ringkasan Cluster)")
c_ring1, c_ring2 = st.columns([1.3, 1])

with c_ring1:
    st.dataframe(df_ringkasan, use_container_width=True, hide_index=True)

with c_ring2:
    fig_bar = px.bar(
        df_prod,
        x="Kategori",
        y="Rata-rata Produktivitas",
        color="Kategori",
        color_discrete_map=hex_map,
        text_auto=".2f",
        title="Perbandingan Rata-rata Produktivitas (Ku/Ha)"
    )
    fig_bar.update_layout(
        paper_bgcolor="#112019",
        plot_bgcolor="#0c1611",
        font_color="#e8f5e9",
        showlegend=False,
        height=240,
        margin=dict(t=40, b=20, l=40, r=20)
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.subheader("💡 Rekomendasi Strategis Berdasarkan Karakteristik Klaster")
r1, r2, r3 = st.columns(3)

with r1:
    st.markdown("""
    <div class="rec-card">
        <h4>🟢 Cluster 1: Produktivitas Tinggi (17 Wilayah)</h4>
        <p>Rata-rata produktivitas tertinggi sebesar <b>60,75 Ku/Ha</b> (Kota Blitar, Kab. Blitar, Kab. Malang, Tulungagung, Mojokerto). 
        Fokus kebijakan: perlindungan lahan pertanian pangan berkelanjutan (LP2B) dari alih fungsi lahan.</p>
    </div>
    """, unsafe_allow_html=True)

with r2:
    st.markdown("""
    <div class="rec-card" style="border-left-color: #f1c40f;">
        <h4>🟡 Cluster 0: Produktivitas Sedang / Sentra Produksi (11 Wilayah)</h4>
        <p>Rata-rata produksi tertinggi sebesar <b>582.944,09 Ton GKG</b> dengan luas panen rata-rata 101.615,45 Ha (Lamongan, Bojonegoro, Ngawi, Jember, Tuban). 
        Fokus kebijakan: jaminan pasokan pupuk bersubsidi, irigasi teknis, dan stabilisasi harga gabah.</p>
    </div>
    """, unsafe_allow_html=True)

with r3:
    st.markdown("""
    <div class="rec-card" style="border-left-color: #e74c3c;">
        <h4>🔴 Cluster 2: Produktivitas Rendah (10 Wilayah)</h4>
        <p>Rata-rata produktivitas <b>51,56 Ku/Ha</b> (Sampang, Bangkalan, Pacitan, Bondowoso, Sumenep, Probolinggo). 
        Fokus kebijakan: rehabilitasi irigasi tadah hujan, penyuluhan agronomi, dan bantuan benih unggul tahan kekeringan.</p>
    </div>
    """, unsafe_allow_html=True)

st.subheader("📋 Tabel Lengkap Hasil Clustering (Sheet: Hasil Clustering)")
st.dataframe(
    df_view[[
        "Kabupaten_Kota", "Cluster", "Kategori", "Luas_Panen_ha",
        "Produktivitas_ku_ha", "Produksi_ton_GKG", "PCA1", "PCA2"
    ]].sort_values(by="Produksi_ton_GKG", ascending=False),
    use_container_width=True,
    hide_index=True
)
