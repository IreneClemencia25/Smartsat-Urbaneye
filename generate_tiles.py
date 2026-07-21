# generate_tiles.py (robust version)
import json
from pathlib import Path
from PIL import Image
from io import BytesIO
import requests
import math
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.utils import img_to_array
import numpy as np
import joblib
from geopy.geocoders import Nominatim
import time

# -----------------------------
# Settings
# -----------------------------
CENTER_LAT = 11.9398285
CENTER_LNG = 79.4945645
GRID_SIZE = 7
SCAN_EXTENT = 0.02
TILE_SIZE = 192
ZOOM = 18
OUTPUT_FILE = "precomputed_tiles.json"

VACANT_URBAN = ["residential", "park", "bareland", "commercial"]

# -----------------------------
# Load CNN + SVM
# -----------------------------
svm = joblib.load("svm_model.pkl")
cnn = MobileNetV2(weights="imagenet", include_top=False, input_shape=(192,192,3), pooling="avg")
DATASET_PATH = Path("data/EuroSAT_RGB")
CLASS_NAMES = sorted([folder.name for folder in DATASET_PATH.iterdir() if folder.is_dir()])

# -----------------------------
# Geocoder
# -----------------------------
geolocator = Nominatim(user_agent="smartsat_precompute")

# -----------------------------
# Helper Functions
# -----------------------------
def latlon_to_tile(lat, lon, zoom=18):
    lat_rad = math.radians(lat)
    n = 2.0 ** zoom
    x_tile = int((lon + 180.0) / 360.0 * n)
    y_tile = int((1.0 - math.log(math.tan(lat_rad) + 1.0 / math.cos(lat_rad)) / math.pi) / 2.0 * n)
    return x_tile, y_tile

def fetch_esri_tile(lat, lon, zoom=18, size=192):
    try:
        x, y = latlon_to_tile(lat, lon, zoom)
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zoom}/{y}/{x}"
        response = requests.get(url, timeout=5)
        img = Image.open(BytesIO(response.content)).convert("RGB").resize((size, size))
        return img
    except:
        return Image.new("RGB", (size, size), color=(200,200,200))

def predict_tile(img):
    try:
        img_array = img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = preprocess_input(img_array)
        features = cnn.predict(img_array, verbose=0)
        pred_index = svm.predict(features)[0]
        return CLASS_NAMES[pred_index]
    except:
        return "unknown"

# -----------------------------
# Generate grid offsets
# -----------------------------
step = SCAN_EXTENT / (GRID_SIZE - 1)
offset_range = [-SCAN_EXTENT/2 + i*step for i in range(GRID_SIZE)]

tiles_data = []

for dx in offset_range:
    for dy in offset_range:
        tile_lat = CENTER_LAT + dx
        tile_lng = CENTER_LNG + dy

        tile_img = fetch_esri_tile(tile_lat, tile_lng)
        pred_class = predict_tile(tile_img)

        # Reverse geocode safely
        try:
            location = geolocator.reverse((tile_lat, tile_lng), exactly_one=True, timeout=10)
            address = location.address if location else "Unknown"
            # Add delay to avoid Nominatim rate limits
            time.sleep(1)
        except:
            address = "Unknown"

        tiles_data.append({
            "lat": tile_lat,
            "lng": tile_lng,
            "class": pred_class,
            "address": address
        })
        print(f"Tile: {tile_lat}, {tile_lng} -> {pred_class} - {address}")

# Save JSON
with open(OUTPUT_FILE, "w") as f:
    json.dump(tiles_data, f, indent=2)

print(f"Precomputed tiles saved to {OUTPUT_FILE}")
