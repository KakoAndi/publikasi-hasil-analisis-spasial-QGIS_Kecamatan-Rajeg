import streamlit as st
import folium
from streamlit_folium import st_folium
import geopandas as gpd

# 1. Judul dan Konfigurasi Halaman Web
st.set_page_config(layout="wide", page_title="WebGIS Keadilan Spasial Kabupaten Tangerang")

st.title("🗺️ Peta Interaktif Keadilan Spasial Akses Bahan Baku PKL")
st.subheader("Analisis Keterjangkauan Pasar Tradisional & Rekomendasi Pasar Satelit di Kabupaten Tangerang")

# Layout Grid: Kiri untuk Ringkasan Eksekutif (Kriteria 3), Kanan untuk Peta Web
col1, col2 = st.columns([1, 3])

with col1:
    st.header("📋 Ringkasan Eksekutif")
    st.markdown("""
    Aplikasi WebGIS ini dirancang untuk membantu **Dinas Koperasi & UMKM** serta **Bappeda Kabupaten Tangerang** dalam mengevaluasi pemerataan akses logistik bahan baku bagi para Pedagang Kaki Lima (PKL).
    
    **Panduan Interaktivitas:**
    * **Pasar Tradisional** disimbolkan dengan penanda lingkaran biru (Aktif Pagi).
    * **Buffer 3 KM** adalah poligon transparan biru muda yang menjadi batas jangkauan ideal.
    * **Klaster PKL Terlayani (Hijau)** menunjukkan area PKL yang dekat dengan pasar.
    * **Blank Spot (Merah)** mengindikasikan wilayah konsentrasi PKL yang terisolasi dari akses pasar tradisional (mayoritas di area utara seperti Mauk & Daon).
    * **Rekomendasi Pasar Satelit (Bintang Merah)** diletaksejajarkan secara presisi di tengah klaster blank spot untuk memangkas rantai pasok.
    """)
    
    # Menambahkan metrik visual interaktif
    st.metric(label="Total Klaster PKL Terlayani", value="Hijau (Akses Aman)")
    st.metric(label="Total Klaster PKL Blank Spot", value="Merah (Butuh Pasar Satelit)")

with col2:
    # 2. Inisialisasi Peta Dasar (Pusatkan di Kabupaten Tangerang)
    m = folium.Map(location=[-6.15, 106.45], zoom_start=11, tiles="cartodbpositron")
    
    # 3. Memuat Data GeoJSON menggunakan GeoPandas dari struktur folder Anda
    try:
        df_pasar = gpd.read_file("data/pasar.geojson")
        df_buffer = gpd.read_file("data/buffer.geojson")
        df_terlayani = gpd.read_file("data/pkl_terlayani.geojson")
        df_blankspot = gpd.read_file("data/blank_spot.geojson")
        df_rekomendasi = gpd.read_file("data/rekomendasi_pasar.geojson")
        
        # --- KRITERIA 1 & 2: STYLING KARTOGRAFI & POP-UP INTERAKTIF ---

        # a. Layer Buffer 3 KM (Poligon transparan biru muda)
        layer_buffer = folium.FeatureGroup(name="Buffer Jangkauan 3 KM (Pasar)")
        folium.GeoJson(
            df_buffer,
            style_function=lambda x: {
                "fillColor": "#a6c8e0",
                "color": "#3182bd",
                "weight": 1.5,
                "fillOpacity": 0.25
            }
        ).add_to(layer_buffer)
        layer_buffer.add_to(m)

        # b. Layer Klaster PKL Terlayani (Poligon Hijau + Pop-up Atribut)
        layer_terlayani = folium.FeatureGroup(name="Klaster PKL Terlayani (Hijau)")
        folium.GeoJson(
            df_terlayani,
            style_function=lambda x: {
                "fillColor": "#2ca02c",
                "color": "#1a601a",
                "weight": 1.5,
                "fillOpacity": 0.6
            },
            tooltip=folium.GeoJsonTooltip(fields=["Kawasan", "Jumlah_PKL"], aliases=["Kawasan:", "Jumlah PKL:"]),
            popup=folium.GeoJsonPopup(fields=["Kawasan", "Jumlah_PKL", "Status_Aks"], aliases=["Nama Kawasan", "Jumlah PKL", "Status Akses"])
        ).add_to(layer_terlayani)
        layer_terlayani.add_to(m)

        # c. Layer Blank Spot PKL (Poligon Merah + Pop-up Atribut)
        layer_blankspot = folium.FeatureGroup(name="Klaster PKL Blank Spot (Merah)")
        folium.GeoJson(
            df_blankspot,
            style_function=lambda x: {
                "fillColor": "#d62728",
                "color": "#8c1d1d",
                "weight": 1.5,
                "fillOpacity": 0.6
            },
            tooltip=folium.GeoJsonTooltip(fields=["Kawasan", "Jumlah_PKL"], aliases=["Kawasan:", "Jumlah PKL:"]),
            popup=folium.GeoJsonPopup(fields=["Kawasan", "Jumlah_PKL", "Status_Aks"], aliases=["Nama Kawasan", "Jumlah PKL", "Status Akses"])
        ).add_to(layer_blankspot)
        layer_blankspot.add_to(m)

        # d. Layer Pasar Tradisional Aktif Pagi (Titik/Marker Biru + Pop-up)
        layer_pasar = folium.FeatureGroup(name="Pasar Tradisional Aktif Pagi")
        for _, row in df_pasar.iterrows():
            if row.geometry and not row.geometry.is_empty:
                coords = [row.geometry.y, row.geometry.x]
                popup_html = f"""
                <div style='font-family: Arial; font-size: 12px; width: 180px;'>
                    <h4 style='margin:0 0 5px 0; color:#3182bd;'>🏪 {row.get('Nama_Pasar', 'Pasar Tradisional')}</h4>
                    <b>Jam Operasional:</b> {row.get('Jam_Operas', '-')}<br>
                    <b>Kapasitas:</b> {row.get('Kapasitas', '-')} Pedagang
                </div>
                """
                folium.Marker(
                    location=coords,
                    icon=folium.Icon(color="blue", icon="shopping-cart", prefix="fa"),
                    popup=folium.Popup(popup_html, max_width=250)
                ).add_to(layer_pasar)
        layer_pasar.add_to(m)

        # e. Layer Lokasi Rekomendasi Pasar Satelit (Titik Bintang / Marker Khusus)
        layer_rekomendasi = folium.FeatureGroup(name="Rekomendasi Lokasi Pasar Satelit")
        for _, row in df_rekomendasi.iterrows():
            if row.geometry and not row.geometry.is_empty:
                coords = [row.geometry.y, row.geometry.x]
                
                # Proteksi jika kolom Alasan/alasan di QGIS tidak konsisten atau hilang
                alasan_teks = row.get('Alasan', row.get('alasan', 'Berada di titik strategis klaster PKL blank spot.'))
                
                popup_html = f"""
                <div style='font-family: Arial; font-size: 12px; width: 220px;'>
                    <h4 style='margin:0 0 5px 0; color:#d62728;'>⭐ Rekomendasi Pasar Satelit</h4>
                    <b>Alasan Pemilihan:</b><br>
                    <span style='color:#555; font-style: italic;'>"{alasan_teks}"</span>
                </div>
                """
                folium.Marker(
                    location=coords,
                    icon=folium.Icon(color="red", icon="star", prefix="fa"),
                    popup=folium.Popup(popup_html, max_width=300)
                ).add_to(layer_rekomendasi)
        layer_rekomendasi.add_to(m)

        # 4. Layer Control (Checkbox Pojok Kanan Atas - Kriteria 2e)
        folium.LayerControl(position="topright", collapsed=False).add_to(m)
        
        # Render Peta Ke Dalam Canvas Web Streamlit
        st_folium(m, width=950, height=600, returned_objects=[])

    except Exception as e:
        st.error(f"Error loading WebGIS data: {e}")
        st.info("Pastikan nama file GeoJSON di dalam folder 'data/' sesuai dengan kode: pasar.geojson, buffer.geojson, pkl_terlayani.geojson, blank_spot.geojson, rekomendasi_pasar.geojson")