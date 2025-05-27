
import pandas as pd
import folium

# TODO, allow file to get name of source file as argument

# Load CSV files
df_camera_pos = pd.read_csv('../outcome/camera_pos.csv')
df_aruco_pos = pd.read_csv('../outcome/aruco_pos_result.csv')

# Combine data for map center calculation
all_coords = pd.concat([df_camera_pos[["Szer. geo.","Dl. geo."]], df_aruco_pos[['Mediana szer. geo.', 'Mediana dl. geo.']]])
center = [all_coords['lat'].mean(), all_coords['lon'].mean()]

# Create the map
map_obj = folium.Map(location=center, zoom_start=6)

# Create feature groups
group_a = folium.FeatureGroup(name='Group A (blue)').add_to(map_obj)
group_b = folium.FeatureGroup(name='Group B (red)').add_to(map_obj)

# Add markers from Group A
for _, row in df_camera_pos.iterrows():
    folium.Marker(
        location=[row['lat'], row['lon']],
        popup=row.get('nazwa', ''),
        icon=folium.Icon(color='blue', icon='info-sign')
    ).add_to(group_a)

# Add markers from Group B
for _, row in df_aruco_pos.iterrows():
    folium.Marker(
        location=[row['lat'], row['lon']],
        popup=row.get('nazwa', ''),
        icon=folium.Icon(color='red', icon='info-sign')
    ).add_to(group_b)

# Add layer control to toggle groups
folium.LayerControl().add_to(map_obj)

# Save to HTML
map_obj.save('map_groups.html')
print("The grouped map has been saved as 'map_groups.html'")