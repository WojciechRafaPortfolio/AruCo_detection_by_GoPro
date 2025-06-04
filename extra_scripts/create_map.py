import webbrowser
from datetime import datetime

import pandas as pd
import folium
import os
import subprocess

# TODO, allow file to get name of source file as argument

# Load CSV files
df_camera_pos = pd.read_csv('../outcome/camera_pos.csv')
df_aruco_pos = pd.read_csv('../outcome/aruco_pos_result.csv')

lat_cam_name = "Szer. geo."
lon_cam_name = "Dl. geo."

lat_aruco_name = "Mediana szer. geo."
lon_aruco_name = "Mediana dl. geo."

is_map_displayed = True

detection_threshold_nr = 30

# Combine data for map center calculation
all_coords = pd.concat([df_camera_pos[[lat_cam_name, lon_cam_name]], df_aruco_pos[[lat_aruco_name, lon_aruco_name]]])
center = [df_camera_pos[lat_cam_name].mean(), df_camera_pos[lon_cam_name].mean()]

# Create the map
map_obj = folium.Map(location=center, zoom_start=6)

# Create feature groups
camera_pos_points = folium.FeatureGroup(name='camaera pos').add_to(map_obj)
aruco_po_points = folium.FeatureGroup(name='aruco pos').add_to(map_obj)

for _, row in df_camera_pos.iterrows():
    folium.Marker(
        location=[row[lat_cam_name], row[lon_cam_name]],
        popup=row.get('Czas', ''),
        icon=folium.Icon(color='blue', icon='info-sign')
    ).add_to(camera_pos_points)

for _, row in df_aruco_pos.iterrows():
    nr_of_detection = row["Ilość detekcji"]
    if nr_of_detection >= detection_threshold_nr:
        folium.Marker(
            location=[row[lat_aruco_name], row[lon_aruco_name]],
            popup=row.get('ArUco nr', ''),
            icon=folium.Icon(color='red', icon='info-sign')
        ).add_to(aruco_po_points)

# Add layer control to toggle groups
folium.LayerControl().add_to(map_obj)

# Save to HTML
out_file_name = "../maps_output/map.html"
out_file_name_archive = '../maps_output_archive/map' + datetime.now().strftime('_%Y-%m-%d_%H-%M') + ".html"
map_obj.save(out_file_name)
map_obj.save(out_file_name_archive)

if is_map_displayed:
    try:  # Windows
        os.startfile(out_file_name)
    except AttributeError:
        try:  # macOS
            subprocess.call(['open', out_file_name])
        except:
            try:  # Linux (np. Fedora)
                subprocess.call(['xdg-open', out_file_name])
            except:
                print('Could not open file.')