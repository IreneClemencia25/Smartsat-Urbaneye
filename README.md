# 🛰️ SmartSat: UrbanEye

SmartSat: UrbanEye is a geospatial analytics platform designed to identify, evaluate, and visualize vacant urban land parcels with high development potential. Built on a resilient Python-based architecture, the dashboard processes complex spatial queries in real time to generate site selection matrices, density heatmaps, and downloadable geographic registries.

---

## 📍 Key Architecture & Features

* **Dual-Engine Geocoding Pipeline:** Primary geographic requests route through OpenStreetMap (Nominatim), backed by a real-time failover to ArcGIS. This eliminates API rate-limiting blocks and connection timeouts during peak usage.
* **Resilient Spatial Failover:** In the event of complete external GIS service degradation, an internal vector generation algorithm computes local spatial coordinate arrays centered on target nodes—preserving sub-second responsiveness without system halts.
* **Reverse-Geocoded Landmark Resolution:** Dynamically maps generated site coordinates to physical landmarks, street intersections, and local sector descriptors prior to external navigation handoff.
* **Optimized Map Engine:** Utilizes Folium dark-matter cartographic tiles, dynamic heatmaps, and asynchronous marker clustering optimized to reduce client-side memory footprint and eliminate browser re-rendering lag.
* **Data Export & Reporting:** Generates structured site registries paired with one-click CSV export options containing exact coordinate pairs, landmark context, and direct Google Maps routing links.

---

## 🛠️ Tech Stack & Infrastructure

* **Dashboard Framework:** Streamlit (Custom Radial Dark Theme)
* **Spatial Mapping & Visualization:** Folium, Streamlit-Folium
* **Geospatial API Wrappers:** Geopy (Nominatim & ArcGIS API integration)
* **Data Pipelines & Vector Math:** Pandas, NumPy

---

## ⚡ Production Engineering Highlights

* **Non-Blocking UI Rendering:** Map components leverage optimized container width constraints and stripped session payloads to prevent Streamlit re-render loops and DOM execution freezes.
* **Fault-Tolerant Network Logic:** Enforces explicit API timeouts (`timeout=4`) across reverse-geocoding calls to prevent thread blocking during network degradation.

---
## 🚀 Execution & Local Setup

To launch the dashboard locally:

```bash
#Run the Streamlit application
 python -m streamlit run app.py

## 🔒 Copyright & Ownership

© All Rights Reserved.

This repository and its underlying source code represent proprietary intellectual property. Unauthorized copying, distribution, modification, reverse engineering, or commercial use of any part of this codebase is strictly prohibited.