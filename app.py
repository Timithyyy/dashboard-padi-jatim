import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk

# Konfigurasi halaman web
st.set_page_config(
    page_title="Klasterisasi Produktivitas Padi Jawa Timur 2025",
    page_icon="🌾",
    layout="wide"
)

# CSS kustom (Latar Belakang Agro-Tech & Kartu Efek Kaca)
st.markdown("""
<style>
    /* Background utama dengan gradasi hijau-emas lembut + pola dot-grid GIS halus */
    [data-testid="stAppViewContainer"] {
        background-color: #0B1110;
        background-image: 
            radial-gradient(circle at 15% 10%, rgba(16, 185, 129, 0.14) 0%, transparent 42%),
            radial-gradient(circle at 88% 20%, rgba(245, 158, 11, 0.08) 0%, transparent 38%),
            radial-gradient(rgba(16, 185, 129, 0.14) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 26px 26px;
        background-attachment: fixed;
    }

    /* Header transparan menyatu dengan background */
    [data-testid="stHeader"] {
        background-color: rgba(11, 17, 16, 0.75);
        backdrop-filter: blur(8px);
    }

    /* Sidebar dark-emerald yang rapi */
    [data-testid="stSidebar"] {
        background-color: #0E1614;
        border-right: 1px solid rgba(16, 185, 129, 0.15);
    }

    /* Kartu KPI dengan efek kaca modern + aksen hijau */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.045), rgba(255, 255, 255, 0.015));
        border: 1px solid rgba(16, 185, 129, 0.22);
        border-top: 3px solid #10B981;
        padding: 15px 18px;
        border-radius: 12px;
        backdrop-filter: blur(6px);
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.25);
    }

    .sidebar-card {
        background-color: rgba(16, 185, 129, 0.06);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# Header Utama ringkas dengan logo padi yang menonjol
st.markdown("""
<div style="display: flex; align-items: center; gap: 18px; margin-bottom: 6px;">
    <div style="
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.25), rgba(245, 158, 11, 0.18));
        border: 1px solid rgba(16, 185, 129, 0.45);
        border-radius: 16px;
        width: 64px;
        height: 64px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 36px;
        box-shadow: 0 4px 16px rgba(16, 185, 129, 0.15);
        flex-shrink: 0;
    ">🌾</div>
    <div>
        <h1 style="margin: 0; padding: 0; font-size: 2.1rem; font-weight: 800; letter-spacing: -0.5px; line-height: 1.2;">
            Klasterisasi Produktivitas Padi Jawa Timur 2025
        </h1>
        <p style="margin: 6px 0 0 0; color: #9CA3AF; font-size: 0.95rem;">
            Sistem Pendukung Keputusan berbasis <b>Pengelompokan K-Means</b> untuk Ketahanan Pangan &amp; Bela Negara
        </p>
    </div>
</div>
""", unsafe_allow_html=True)
st.divider()

# --- PANEL SAMPING (SIDEBAR) ---
with st.sidebar:
    st.markdown("## ⚙️ Panel Kontrol")
    st.caption("Atur sumber data dan saringan klaster wilayah.")

    with st.expander("📁 Sumber Data (.xlsx)", expanded=False):
        uploaded_file = st.file_uploader(
            "Unggah Berkas Hasil Klasterisasi",
            type=["xlsx"],
            label_visibility="collapsed"
        )
        st.caption("Secara bawaan otomatis membaca `Hasil_Clustering_Padi_Jawa_Timur_2025.xlsx`")

    @st.cache_data
    def load_data(file):
        if file is not None:
            return pd.read_excel(file, sheet_name='Hasil Clustering')
        else:
            return pd.read_excel('Hasil_Clustering_Padi_Jawa_Timur_2025.xlsx', sheet_name='Hasil Clustering')

    try:
        df = load_data(uploaded_file)
    except ValueError:
        st.error("❌ Lembar kerja `'Hasil Clustering'` tidak ditemukan. Pastikan menggunakan berkas hasil klasterisasi yang sesuai.")
        st.stop()
    except Exception:
        st.warning("⚠️ Berkas Excel bawaan belum ditemukan di folder proyek. Silakan unggah berkas `.xlsx` di atas.")
        st.stop()

    # Validasi kolom wajib
    kolom_wajib = {'Kabupaten_Kota', 'Luas_Panen_ha', 'Produktivitas_ku_ha', 'Produksi_ton_GKG', 'Kategori'}
    if not kolom_wajib.issubset(set(df.columns)):
        kolom_kurang = ", ".join(sorted(kolom_wajib - set(df.columns)))
        st.error(f"❌ Susunan kolom tidak sesuai. Kolom yang belum tersedia: `{kolom_kurang}`.")
        st.stop()

    st.divider()
    st.markdown("### 🎯 Saring Kategori Klaster")
    st.caption("Aktifkan kategori yang ingin ditampilkan:")

    jml_tinggi = len(df[df['Kategori'] == 'Produktivitas Tinggi'])
    jml_sedang = len(df[df['Kategori'] == 'Produktivitas Sedang'])
    jml_rendah = len(df[df['Kategori'] == 'Produktivitas Rendah'])

    pilihan_kategori = []
    with st.container(border=True):
        if st.toggle(f"🟢 Tinggi  ({jml_tinggi} Kab/Kota)", value=True):
            pilihan_kategori.append('Produktivitas Tinggi')
        if st.toggle(f"🟠 Sedang  ({jml_sedang} Kab/Kota)", value=True):
            pilihan_kategori.append('Produktivitas Sedang')
        if st.toggle(f"🔴 Rendah  ({jml_rendah} Kab/Kota)", value=True):
            pilihan_kategori.append('Produktivitas Rendah')

    st.divider()
    st.markdown(
        """
        <div class="sidebar-card">
            <b>ℹ️ Informasi Model</b><br>
- Metode: <b>K-Means (K = 3)</b><br>
- Silhouette Score: <b>0,389</b><br>
- Cakupan: <b>38 Kab/Kota Jatim</b><br>
- Variabel: Luas Panen, Produktivitas, Produksi GKG
        </div>
        """,
        unsafe_allow_html=True
    )

df_filtered = df[df['Kategori'].isin(pilihan_kategori)].copy()

if df_filtered.empty:
    st.info("👈 Silakan aktifkan minimal satu kategori klaster pada panel di sebelah kiri.")
    st.stop()

# Palet Warna
COLOR_MAP = {
    'Produktivitas Tinggi': '#10B981',
    'Produktivitas Sedang': '#F59E0B',
    'Produktivitas Rendah': '#EF4444'
}

RGB_MAP = {
    'Produktivitas Tinggi': [16, 185, 129, 220],
    'Produktivitas Sedang': [245, 158, 11, 220],
    'Produktivitas Rendah': [239, 68, 68, 220]
}

# --- 1. KARTU RINGKASAN INDIKATOR UTAMA ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Wilayah Terpilih", f"{len(df_filtered)} Kab/Kota")
col2.metric("Rata-rata Produktivitas", f"{df_filtered['Produktivitas_ku_ha'].mean():.2f} Ku/Ha")
col3.metric("Rata-rata Luas Panen", f"{df_filtered['Luas_Panen_ha'].mean():,.0f} Ha")
col4.metric("Rata-rata Produksi", f"{df_filtered['Produksi_ton_GKG'].mean():,.0f} Ton")

st.divider()

# --- 2. PETA 3D GEOGRAFIS & VISUALISASI ---
kiri, kanan = st.columns([1.15, 1.05], gap="large")

with kiri:
    st.subheader("🗺️ Peta 3D Persebaran Klaster Jawa Timur")

    koordinat_jatim = {
        'KABUPATEN PACITAN': [-8.13, 111.17], 'KABUPATEN PONOROGO': [-7.87, 111.46],
        'KABUPATEN TRENGGALEK': [-8.08, 111.71], 'KABUPATEN TULUNGAGUNG': [-8.09, 111.90],
        'KABUPATEN BLITAR': [-8.10, 112.25], 'KABUPATEN KEDIRI': [-7.82, 112.05],
        'KABUPATEN MALANG': [-8.13, 112.63], 'KABUPATEN LUMAJANG': [-8.13, 113.22],
        'KABUPATEN JEMBER': [-8.17, 113.70], 'KABUPATEN BANYUWANGI': [-8.22, 114.37],
        'KABUPATEN BONDOWOSO': [-7.91, 113.82], 'KABUPATEN SITUBONDO': [-7.71, 114.01],
        'KABUPATEN PROBOLINGGO': [-7.86, 113.38], 'KABUPATEN PASURUAN': [-7.73, 112.83],
        'KABUPATEN SIDOARJO': [-7.45, 112.72], 'KABUPATEN MOJOKERTO': [-7.55, 112.48],
        'KABUPATEN JOMBANG': [-7.55, 112.23], 'KABUPATEN NGANJUK': [-7.60, 111.90],
        'KABUPATEN MADIUN': [-7.62, 111.65], 'KABUPATEN MAGETAN': [-7.65, 111.33],
        'KABUPATEN NGAWI': [-7.40, 111.44], 'KABUPATEN BOJONEGORO': [-7.15, 111.88],
        'KABUPATEN TUBAN': [-6.90, 112.05], 'KABUPATEN LAMONGAN': [-7.12, 112.42],
        'KABUPATEN GRESIK': [-7.16, 112.65], 'KABUPATEN BANGKALAN': [-7.05, 112.93],
        'KABUPATEN SAMPANG': [-7.15, 113.25], 'KABUPATEN PAMEKASAN': [-7.16, 113.48],
        'KABUPATEN SUMENEP': [-7.01, 113.86], 'KOTA KEDIRI': [-7.82, 112.01],
        'KOTA BLITAR': [-8.10, 112.16], 'KOTA MALANG': [-7.98, 112.63],
        'KOTA PROBOLINGGO': [-7.75, 113.21], 'KOTA PASURUAN': [-7.64, 112.90],
        'KOTA MOJOKERTO': [-7.47, 112.43], 'KOTA MADIUN': [-7.63, 111.52],
        'KOTA SURABAYA': [-7.25, 112.75], 'KOTA BATU': [-7.87, 112.52]
    }

    map_rows = []
    for _, row in df_filtered.iterrows():
        nama_wil = str(row['Kabupaten_Kota']).upper().strip()
        koor = koordinat_jatim.get(nama_wil)
        if koor is None:
            for k, v in koordinat_jatim.items():
                if nama_wil in k or k in nama_wil:
                    koor = v
                    break
        if koor:
            map_rows.append({
                'Kabupaten_Kota': row['Kabupaten_Kota'],
                'Kategori': row['Kategori'],
                'Produktivitas': round(row['Produktivitas_ku_ha'], 2),
                'Produksi': f"{row['Produksi_ton_GKG']:,.0f}",
                'lat': koor[0],
                'lon': koor[1],
                'tinggi_3d': float(row['Produktivitas_ku_ha']) * 650,
                'warna': RGB_MAP.get(row['Kategori'], [59, 130, 246, 220])
            })

    df_map = pd.DataFrame(map_rows)

    basemap_layer = pdk.Layer(
        "TileLayer",
        data="https://c.tile.openstreetmap.org/{z}/{x}/{y}.png",
        min_zoom=0,
        max_zoom=19,
        tile_size=256,
    )

    column_layer = pdk.Layer(
        "ColumnLayer",
        data=df_map,
        get_position=["lon", "lat"],
        get_elevation="tinggi_3d",
        elevation_scale=1,
        radius=5500,
        get_fill_color="warna",
        pickable=True,
        auto_highlight=True,
        extruded=True,
    )

    view_state = pdk.ViewState(
        latitude=-7.65,
        longitude=112.65,
        zoom=7.1,
        pitch=45,
        bearing=-8
    )

    st.pydeck_chart(
        pdk.Deck(
            layers=[basemap_layer, column_layer],
            initial_view_state=view_state,
            tooltip={
                "html": "<b>{Kabupaten_Kota}</b><br/>Kategori: {Kategori}<br/>Produktivitas: <b>{Produktivitas} Ku/Ha</b><br/>Produksi: {Produksi} Ton",
                "style": {"backgroundColor": "#111827", "color": "white", "fontSize": "12px", "borderRadius": "8px"}
            }
        ),
        height=440
    )
    st.caption("🟢 Tinggi  |  🟠 Sedang  |  🔴 Rendah — *Tinggi pilar 3D menunjukkan produktivitas (Ku/Ha). Geser atau klik kanan untuk memutar sudut 3D*")

with kanan:
    st.subheader("📊 Analisis Visual Klaster")
    tab1, tab2, tab3 = st.tabs(["✨ Sebaran Klaster (PCA)", "🏆 Peringkat Wilayah", "🍩 Proporsi Klaster"])

    with tab1:
        if 'PCA1' in df_filtered.columns and 'PCA2' in df_filtered.columns:
            fig_pca = go.Figure()

            for kat in ['Produktivitas Tinggi', 'Produktivitas Sedang', 'Produktivitas Rendah']:
                sub = df_filtered[df_filtered['Kategori'] == kat]
                if not sub.empty:
                    fig_pca.add_trace(go.Scatter(
                        x=sub['PCA1'],
                        y=sub['PCA2'],
                        mode='markers',
                        name=kat.replace('Produktivitas ', ''),
                        text=sub['Kabupaten_Kota'],
                        customdata=np.stack((sub['Produktivitas_ku_ha'], sub['Produksi_ton_GKG']), axis=-1),
                        hovertemplate=(
                            "<b>%{text}</b><br>"
                            "Kategori: " + kat.replace('Produktivitas ', '') + "<br>"
                            "Produktivitas: <b>%{customdata[0]:.2f} Ku/Ha</b><br>"
                            "Produksi: %{customdata[1]:,.0f} Ton<extra></extra>"
                        ),
                        marker=dict(
                            size=14,
                            color=COLOR_MAP[kat],
                            opacity=0.92,
                            line=dict(width=1.8, color='rgba(255,255,255,0.85)')
                        )
                    ))

            # Titik Pusat (Centroid)
            centroids = df_filtered.groupby('Kategori')[['PCA1', 'PCA2']].mean().reset_index()
            fig_pca.add_trace(go.Scatter(
                x=centroids['PCA1'],
                y=centroids['PCA2'],
                mode='markers',
                name='Titik Pusat',
                hovertemplate="<b>Titik Pusat Klaster</b><br>PCA1: %{x:.2f}<br>PCA2: %{y:.2f}<extra></extra>",
                marker=dict(
                    symbol='diamond',
                    size=13,
                    color='#FBBF24',
                    line=dict(width=2, color='#111827')
                )
            ))

            fig_pca.add_hline(y=0, line_dash="dash", line_color="rgba(16, 185, 129, 0.25)", line_width=1)
            fig_pca.add_vline(x=0, line_dash="dash", line_color="rgba(16, 185, 129, 0.25)", line_width=1)

            x_min, x_max = df_filtered['PCA1'].min(), df_filtered['PCA1'].max()
            y_min, y_max = df_filtered['PCA2'].min(), df_filtered['PCA2'].max()
            x_pad = max((x_max - x_min) * 0.18, 0.2)
            y_pad = max((y_max - y_min) * 0.18, 0.2)

            fig_pca.update_layout(
                height=405,
                margin=dict(l=20, r=20, t=55, b=20),
                xaxis_title="Komponen Utama 1 (PCA1)",
                yaxis_title="Komponen Utama 2 (PCA2)",
                font=dict(color="#D1D5DB", size=12),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.04,
                    xanchor="left",
                    x=0,
                    bgcolor="rgba(17, 24, 39, 0.75)",
                    bordercolor="rgba(16, 185, 129, 0.22)",
                    borderwidth=1,
                    font=dict(size=11.5)
                ),
                plot_bgcolor="rgba(14, 22, 20, 0.90)",
                paper_bgcolor="rgba(14, 22, 20, 0.70)",
                xaxis=dict(
                    range=[x_min - x_pad, x_max + x_pad],
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.06)",
                    zeroline=False
                ),
                yaxis=dict(
                    range=[y_min - y_pad, y_max + y_pad],
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.06)",
                    zeroline=False
                ),
            )
            st.plotly_chart(fig_pca, use_container_width=True, config={'displayModeBar': 'hover', 'displaylogo': False})
        else:
            st.info("Kolom PCA1/PCA2 tidak tersedia pada data.")

    with tab2:
        top12 = df_filtered.sort_values('Produktivitas_ku_ha', ascending=True).tail(12)
        fig_bar = px.bar(
            top12,
            x='Produktivitas_ku_ha',
            y='Kabupaten_Kota',
            orientation='h',
            color='Kategori',
            color_discrete_map=COLOR_MAP,
            text=top12['Produktivitas_ku_ha'].round(1),
            labels={'Produktivitas_ku_ha': 'Produktivitas (Ku/Ha)', 'Kabupaten_Kota': ''}
        )
        fig_bar.update_traces(textposition='outside', marker_line_width=0)
        fig_bar.update_layout(
            height=405,
            margin=dict(l=15, r=35, t=25, b=15),
            showlegend=False,
            font=dict(color="#D1D5DB", size=12),
            plot_bgcolor="rgba(14, 22, 20, 0.90)",
            paper_bgcolor="rgba(14, 22, 20, 0.70)",
            xaxis=dict(showgrid=True, gridcolor="rgba(255, 255, 255, 0.06)", range=[0, top12['Produktivitas_ku_ha'].max() * 1.15]),
            yaxis=dict(showgrid=False)
        )
        st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': 'hover', 'displaylogo': False})

    with tab3:
        ringkasan_klaster = df_filtered['Kategori'].value_counts().reset_index()
        ringkasan_klaster.columns = ['Kategori', 'Jumlah']
        fig_donut = px.pie(
            ringkasan_klaster,
            values='Jumlah',
            names='Kategori',
            hole=0.58,
            color='Kategori',
            color_discrete_map=COLOR_MAP
        )
        fig_donut.update_traces(
            textposition='inside',
            textinfo='percent+value',
            marker=dict(line=dict(color='#0E1614', width=2.5))
        )
        fig_donut.update_layout(
            height=405,
            margin=dict(l=15, r=15, t=25, b=25),
            font=dict(color="#D1D5DB", size=12),
            legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
            paper_bgcolor="rgba(14, 22, 20, 0.70)"
        )
        st.plotly_chart(fig_donut, use_container_width=True, config={'displayModeBar': 'hover', 'displaylogo': False})

st.divider()

# --- 3. TABEL DATA WILAYAH ---
head_kiri, head_tengah, head_kanan = st.columns([1.45, 0.95, 0.50], vertical_alignment="bottom")
with head_kiri:
    st.subheader("📋 Rincian Data Wilayah")
    st.caption(
        "Diurutkan berdasarkan produktivitas tertinggi (Ku/Ha). "
        "💡 *Arahkan kursor ke pojok kanan atas tabel untuk: 👁️ Atur Kolom • 📥 Unduh CSV • 🔍 Cari Cepat • ⛶ Layar Penuh*"
    )
with head_tengah:
    cari_kota = st.text_input(
        "Cari Wilayah",
        placeholder="🔍 Cari Kabupaten/Kota (misal: Lamongan)...",
        label_visibility="collapsed"
    )

if cari_kota:
    df_tampil = df_filtered[df_filtered['Kabupaten_Kota'].str.contains(cari_kota, case=False, na=False)].copy()
else:
    df_tampil = df_filtered.copy()

badge_kategori = {
    'Produktivitas Tinggi': '🟢 Produktivitas Tinggi',
    'Produktivitas Sedang': '🟠 Produktivitas Sedang',
    'Produktivitas Rendah': '🔴 Produktivitas Rendah'
}
df_tampil['Status_Klaster'] = df_tampil['Kategori'].map(badge_kategori).fillna(df_tampil['Kategori'])
df_tampil = df_tampil.sort_values(by='Produktivitas_ku_ha', ascending=False).reset_index(drop=True)

with head_kanan:
    csv_export = df_tampil[['Kabupaten_Kota', 'Luas_Panen_ha', 'Produktivitas_ku_ha', 'Produksi_ton_GKG', 'Kategori']].to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Unduh Data",
        data=csv_export,
        file_name="hasil_klasterisasi_padi_jatim.csv",
        mime="text/csv",
        use_container_width=True
    )

kolom_tampil = ['Kabupaten_Kota', 'Luas_Panen_ha', 'Produktivitas_ku_ha', 'Produksi_ton_GKG', 'Status_Klaster']
max_prod = float(df['Produktivitas_ku_ha'].max())

st.dataframe(
    df_tampil[kolom_tampil],
    use_container_width=True,
    hide_index=True,
    height=360,
    column_config={
        "Kabupaten_Kota": st.column_config.TextColumn("Kabupaten / Kota", width="medium"),
        "Luas_Panen_ha": st.column_config.NumberColumn("Luas Panen (Ha)", format="%,.0f Ha"),
        "Produktivitas_ku_ha": st.column_config.ProgressColumn(
            "Produktivitas (Ku/Ha)",
            format="%.2f Ku/Ha",
            min_value=0,
            max_value=max_prod
        ),
        "Produksi_ton_GKG": st.column_config.NumberColumn("Produksi GKG (Ton)", format="%,.0f Ton"),
        "Status_Klaster": st.column_config.TextColumn("Kategori Klaster", width="medium"),
    }
)

st.markdown("<br>", unsafe_allow_html=True)

# --- 4. INTERPRETASI & REKOMENDASI ALAT TEKNOLOGI PERTANIAN (GABUNG) ---
st.subheader("🚜 Interpretasi Klaster & Rekomendasi Alat Teknologi Pertanian")
st.caption("Pemetaan karakteristik klaster beserta strategi intervensi alsintan untuk mendukung ketahanan pangan dan bela negara.")

rek1, rek2, rek3 = st.columns(3, gap="medium")

with rek1:
    st.markdown("""
    <div style="background: rgba(16, 185, 129, 0.06); border: 1px solid rgba(16, 185, 129, 0.25); border-left: 4px solid #10B981; border-radius: 10px; padding: 16px; height: 100%;">
        <div style="font-weight: 700; color: #10B981; margin-bottom: 4px; font-size: 15px;">🟢 Klaster Tinggi (17 Wilayah)</div>
        <div style="font-size: 11.5px; color: #9CA3AF; margin-bottom: 10px;">Luas Panen: <b>18.619 ha</b> • Produktivitas: <b>60,75 ku/ha</b> • Porsi: <b>18,5%</b></div>
        <div style="font-size: 13.5px; color: #D1D5DB; line-height: 1.55;">
            <b>Interpretasi:</b> Didominasi wilayah perkotaan dan lahan sempit (Blitar, Malang, Tulungagung) dengan tingkat produktivitas tertinggi di Jawa Timur.<br><br>
            <b>Rekomendasi Alsintan:</b> Mempertahankan produktivitas menggunakan alat berkapasitas kecil (<i>hand tractor</i>, <i>mini combine</i>, <i>power thresher</i>) serta <b>teknologi pertanian presisi</b>, sekaligus menjadi wilayah percontohan.
        </div>
    </div>
    """, unsafe_allow_html=True)

with rek2:
    st.markdown("""
    <div style="background: rgba(245, 158, 11, 0.06); border: 1px solid rgba(245, 158, 11, 0.25); border-left: 4px solid #F59E0B; border-radius: 10px; padding: 16px; height: 100%;">
        <div style="font-weight: 700; color: #F59E0B; margin-bottom: 4px; font-size: 15px;">🟠 Klaster Sedang (11 Wilayah)</div>
        <div style="font-size: 11.5px; color: #9CA3AF; margin-bottom: 10px;">Luas Panen: <b>101.615 ha</b> • Produktivitas: <b>57,98 ku/ha</b> • Porsi: <b>61,4%</b></div>
        <div style="font-size: 13.5px; color: #D1D5DB; line-height: 1.55;">
            <b>Interpretasi:</b> Sentra lumbung pangan utama provinsi (Lamongan, Bojonegoro, Ngawi, Jember, Tuban, Madiun) yang menopang lebih dari separuh produksi Jatim.<br><br>
            <b>Rekomendasi Alsintan:</b> Peningkatan efisiensi melalui <i>combine harvester</i>, <i>rice transplanter</i>, dan <i>drone sprayer</i> berbasis pengelolaan bersama (<b>UPJA</b>), dengan perhatian khusus pada Jember, Bojonegoro, dan Nganjuk.
        </div>
    </div>
    """, unsafe_allow_html=True)

with rek3:
    st.markdown("""
    <div style="background: rgba(239, 68, 68, 0.06); border: 1px solid rgba(239, 68, 68, 0.25); border-left: 4px solid #EF4444; border-radius: 10px; padding: 16px; height: 100%;">
        <div style="font-weight: 700; color: #EF4444; margin-bottom: 4px; font-size: 15px;">🔴 Klaster Rendah (10 Wilayah)</div>
        <div style="font-size: 11.5px; color: #9CA3AF; margin-bottom: 10px;">Luas Panen: <b>40.706 ha</b> • Produktivitas: <b>51,56 ku/ha</b> • Porsi: <b>20,1%</b></div>
        <div style="font-size: 13.5px; color: #D1D5DB; line-height: 1.55;">
            <b>Interpretasi:</b> Terkonsentrasi di Pulau Madura, kawasan Tapal Kuda/timur, dan Pacitan dengan kendala pengairan sawah tadah hujan.<br><br>
            <b>Rekomendasi Alsintan:</b> Perbaikan dasar budidaya melalui <b>pompa air dan irigasi perpompaan</b>, penggunaan <i>hand tractor</i> serta <i>rice transplanter</i> untuk menyeragamkan tanam, disertai pemetaan air dan pelatihan operator.
        </div>
    </div>
    """, unsafe_allow_html=True)

# Catatan Kaki Akademik
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: #6B7280; font-size: 12.5px; padding-top: 14px; border-top: 1px solid rgba(255, 255, 255, 0.08);">
    Sumber Data: <b>Badan Pusat Statistik (BPS) Provinsi Jawa Timur (2025)</b> &nbsp;•&nbsp; Pemodelan: <b>Pengelompokan K-Means (K=3)</b> &nbsp;•&nbsp; Purwarupa Sistem Pendukung Keputusan Ketahanan Pangan &amp; Bela Negara
</div>
""", unsafe_allow_html=True)