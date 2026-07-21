# app.py
import streamlit as st
import folium
from streamlit_folium import st_folium
import joblib
import numpy as np
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.utils import load_img, img_to_array
from pathlib import Path
from PIL import Image
from io import BytesIO
from geopy.geocoders import Nominatim
import requests

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="🌍 SmartSat: UrbanEye",
    page_icon="🛰️",
    layout="wide"
)

# -----------------------------
# Dark Animated Background CSS (kept for dashboard feel)
# -----------------------------
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at 50% 50%, #0d1117, #1a1a1a, #111827);
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: #ffffff;
    font-family: 'Segoe UI', sans-serif;
}

.title {
    text-align: center;
    color: #00ffff;
    font-size: 48px;
    font-weight: bold;
    text-shadow: 2px 2px 4px #000000;
}

.subtitle {
    text-align: center;
    color: #7fffd4;
    font-size: 22px;
    margin-bottom: 20px;
    text-shadow: 1px 1px 3px #000000;
}

@keyframes gradientBG {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Header
# -----------------------------
st.markdown('<div class="title">🌍 SmartSat: UrbanEye</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Real-Time Urban & Environmental Monitor</div>', unsafe_allow_html=True)
st.markdown(
    "Enter a location to explore urban zones instantly on an interactive map. "
    "SmartSat detects urban areas and provides actionable insights for city planning."
)

# -----------------------------
# Geocoding using OpenStreetMap
# -----------------------------
geolocator = Nominatim(user_agent="smartsat_app")
st.header("📍 Enter a Location")
location_input = st.text_input("Enter a city, address, or coordinates (lat,lng)")

lat, lng = None, None
if location_input:
    try:
        # If user enters coordinates directly
        if "," in location_input:
            lat, lng = map(float, location_input.split(","))
            st.success(f"Coordinates: {lat}, {lng}")
        else:
            location = geolocator.geocode(location_input)
            if location:
                lat = location.latitude
                lng = location.longitude
                st.success(f"Location found: {lat}, {lng}")
            else:
                st.error("Location not found. Try another address.")
    except Exception as e:
        st.error(f"Error: {e}")

# -----------------------------
# CNN + SVM setup
# -----------------------------
svm = joblib.load("svm_model.pkl")
cnn = MobileNetV2(weights="imagenet", include_top=False, input_shape=(192,192,3), pooling="avg")
DATASET_PATH = Path("data/EuroSAT_RGB")
CLASS_NAMES = sorted([folder.name for folder in DATASET_PATH.iterdir() if folder.is_dir()])

# -----------------------------
# Helper functions
# -----------------------------
def fetch_tile_osm(lat, lng, zoom=18, size=192):
    """
    Fetch satellite tile from OpenStreetMap (placeholder)
    """
    img = Image.new("RGB", (size, size), color=(200, 200, 200))  # light placeholder
    return img

def predict_tile(img):
    img_array = img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)
    features = cnn.predict(img_array, verbose=0)
    pred_index = svm.predict(features)[0]
    return CLASS_NAMES[pred_index]

# -----------------------------
# Map & Urban Prediction
# -----------------------------
if lat and lng:
    st.header("🗺️ Urban Area Map")
    # Light-themed map
    m = folium.Map(location=[lat, lng], zoom_start=16, tiles="CartoDB positron")

    step = 0.0003
    urban_count = 0
    total_tiles = 0

    for dx in [-step, 0, step]:
        for dy in [-step, 0, step]:
            total_tiles += 1
            tile_lat = lat + dx
            tile_lng = lng + dy
            tile_img = fetch_tile_osm(tile_lat, tile_lng)
            pred_class = predict_tile(tile_img)

            # Adjusted marker colors for light map
            if pred_class.lower() in ["industrial", "residential", "highway", "urban"]:
                urban_count += 1
                folium.CircleMarker(
                    location=[tile_lat, tile_lng],
                    radius=8,
                    color="#d73027",
                    fill=True,
                    fill_color="#fc8d59",
                    fill_opacity=0.7,
                    popup=f"{pred_class}"
                ).add_to(m)
            else:
                folium.CircleMarker(
                    location=[tile_lat, tile_lng],
                    radius=6,
                    color="#1a9850",
                    fill=True,
                    fill_color="#66bd63",
                    fill_opacity=0.5,
                    popup=f"{pred_class}"
                ).add_to(m)

    st_folium(m, width=700, height=500)
    st.markdown(f"**Urban tiles:** {urban_count}/{total_tiles} ({urban_count/total_tiles*100:.2f}%)")
