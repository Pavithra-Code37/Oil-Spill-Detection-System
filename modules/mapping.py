
import folium


def create_spill_map(latitude, longitude, severity="Unknown"):

    if not (-90 <= latitude <= 90):
        raise ValueError("Invalid latitude.")

    if not (-180 <= longitude <= 180):
        raise ValueError("Invalid longitude.")

    map_object = folium.Map(
        location=[latitude, longitude],
        zoom_start=10
    )

    folium.Marker(
        location=[latitude, longitude],
        popup=f"Potential Spill Candidate - {severity}",
        tooltip="Candidate Location"
    ).add_to(map_object)

    return map_object
