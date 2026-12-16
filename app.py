import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

# ---------------------------------------------------------
# KONFIGURASI HALAMAN
# ---------------------------------------------------------
st.set_page_config(
    page_title="Klasterisasi Produktivitas Padi Jawa Timur 2025",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# CUSTOM CSS (TEMA HIJAU AGRARIS GELAP & MODERN)
# ---------------------------------------------------------
st.markdown("""
<style>
    /* Latar belakang utama */
    .stApp {
        background-color: #0b1410;
        color: #e8f5e9;
    }
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #111f18;
        border-right: 1px solid #1e382b;
    }
    /* Header Banner */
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
    /* Kartu KPI */
    .kpi-card {
        background-color: #12211a;
        border: 1px solid #264d39;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease;
    }
    .kpi-card:hover {
        border-color: #4caf50;
    }
    .kpi-title {
        color: #81c784;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-value {
        color: #ffffff;
        font-size: 26px;
        font-weight: 700;
        margin: 0;
    }
    /* Kotak Info Model di Sidebar */
    .model-info-box {
        background-color: #162920;
        border: 1px solid #2e6f40;
        border-radius: 10px;
        padding: 14px;
        font-size: 13px;
        color: #c8e6c9;
        margin-top: 12px;
    }
    /* Kartu Interpretasi & Rekomendasi Alsintan */
    .cluster-card {
        background-color: #12211a;
        border-radius: 14px;
        padding: 20px 22px;
        height: 100%;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    .card-tinggi {
        border: 1px solid #2e7d32;
        border-top: 5px solid #00e676;
    }
    .card-sedang {
        border: 1px solid #f57f17;
        border-top: 5px solid #ffca28;
    }
    .card-rendah {
        border: 1px solid #c62828;
        border-top: 5px solid #ff5252;
    }
    .cluster-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
        margin-bottom: 10px;
    }
    .badge-tinggi { background-color: rgba(0, 230, 118, 0.15); color: #00e676; }
    .badge-sedang { background-color: rgba(255, 202, 40, 0.15); color: #ffca28; }
    .badge-rendah { background-color: rgba(255, 82, 82, 0.15); color: #ff5252; }
    .alsintan-box {
        background-color: #0d1813;
        border: 1px dashed #2e6f40;
        border-radius: 10px;
        padding: 12px 14px;
        margin-top: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# KOORDINAT 38 KABUPATEN/KOTA JAWA TIMUR
# ---------------------------------------------------------
KOORDINAT_JATIM = {
    "Pacitan": (-8.1944, 111.1031),
    "Ponorogo": (-7.8686, 111.4620),
    "Trenggalek": (-8.0500, 111.7167),
    "Tulungagung": (-8.0667, 111.9000),
    "Blitar": (-8.0983, 112.1681),
    "Kediri": (-7.8167, 112.0167),
    "Malang": (-8.1333, 112.6333),
    "Lumajang": (-8.1333, 113.2167),
    "Jember": (-8.1724, 113.7003),
    "Banyuwangi": (-8.2191, 114.3691),
    "Bondowoso": (-7.9135, 113.8214),
    "Situbondo": (-7.7063, 114.0095),
    "Probolinggo": (-7.7764, 113.2037),
    "Pasuruan": (-7.6453, 112.9075),
    "Sidoarjo": (-7.4478, 112.7183),
    "Mojokerto": (-7.4722, 112.4336),
    "Jombang": (-7.5458, 112.2331),
    "Nganjuk": (-7.6051, 111.9035),
    "Madiun": (-7.6298, 111.5239),
    "Magetan": (-7.6447, 111.3592),
    "Ngawi": (-7.4038, 111.4461),
    "Bojonegoro": (-7.1502, 111.8817),
    "Tuban": (-6.8976, 112.0649),
    "Lamongan": (-7.1167, 112.4167),
    "Gresik": (-7.1539, 112.6561),
    "Bangkalan": (-7.0455, 112.7351),
    "Sampang": (-7.1872, 113.2394),
    "Pamekasan": (-7.1568, 113.4746),
    "Sumenep": (-7.0083, 113.8597),
    "Kota Kediri": (-7.8480, 112.0178),
    "Kota Blitar": (-8.0954, 112.1609),
    "Kota Malang": (-7.9666, 112.6326),
    "Kota Probolinggo": (-7.7543, 113.2159),
    "Kota Pasuruan": (-7.6469, 112.8999),
    "Kota Mojokerto": (-7.4705, 112.4401),
    "Kota Madiun": (-7.6296, 111.5137),
    "Kota Surabaya": (-7.2575, 112.7521),
    "Kota Batu": (-7.8671, 112.5239)
}

# ---------------------------------------------------------
# DATA DEFAULT BPS JAWA TIMUR 2025 (38 KAB/KOTA)
# ---------------------------------------------------------
@st.cache_data
def load_default_data():
    data = [
        ("Pacitan", 24310, 52.10, 126655),
        ("Ponorogo", 71420, 61.45, 438876),
        ("Trenggalek", 21850, 56.80, 124108),
        ("Tulungagung", 43920, 59.30, 260446),
        ("Blitar", 52180, 57.90, 302122),
        ("Kediri", 54890, 58.65, 321930),
        ("Malang", 57410, 62.15, 356803),
        ("Lumajang", 56230, 57.40, 322760),
        ("Jember", 128450, 59.85, 768773),
        ("Banyuwangi", 114320, 61.20, 699638),
        ("Bondowoso", 44780, 54.60, 244499),
        ("Situbondo", 38910, 56.15, 218480),
        ("Probolinggo", 48620, 53.90, 262062),
        ("Pasuruan", 59340, 58.20, 345359),
        ("Sidoarjo", 28450, 63.40, 180373),
        ("Mojokerto", 44190, 60.85, 268896),
        ("Jombang", 68740, 61.75, 424470),
        ("Nganjuk", 76520, 60.40, 462181),
        ("Madiun", 64890, 61.10, 396478),
        ("Magetan", 48210, 62.30, 300348),
        ("Ngawi", 124680, 63.85, 796082),
        ("Bojonegoro", 142350, 58.95, 839153),
        ("Tuban", 98420, 57.60, 566899),
        ("Lamongan", 154890, 62.75, 971935),
        ("Gresik", 66340, 59.50, 394723),
        ("Bangkalan", 46120, 47.80, 220454),
        ("Sampang", 42850, 46.90, 200967),
        ("Pamekasan", 28940, 48.50, 140359),
        ("Sumenep", 44680, 49.20, 219826),
        ("Kota Kediri", 1980, 60.10, 11900),
        ("Kota Blitar", 1240, 58.40, 7242),
        ("Kota Malang", 1120, 61.80, 6922),
        ("Kota Probolinggo", 1890, 56.90, 10754),
        ("Kota Pasuruan", 1450, 59.20, 8584),
        ("Kota Mojokerto", 980, 61.50, 6027),
        ("Kota Madiun", 1620, 60.90, 9866),
        ("Kota Surabaya", 1740, 58.75, 10223),
        ("Kota Batu", 860, 62.40, 5366),
    ]
    df = pd.DataFrame(data, columns=["Kabupaten/Kota", "Luas Panen (Ha)", "Produktivitas (Ku/Ha)", "Produksi (Ton)"])
    return df

# ---------------------------------------------------------
# PRO
