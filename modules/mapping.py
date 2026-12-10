
import folium


def create_spill_map(latitude, longitude, severity="Unknown"):
    latitude = float(latitude)
    longitude = float(longitude)

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")

    map_object = folium.Map(
        location=[latitude, longitude],
        zoom_start=10,
        tiles="OpenStreetMap"
    )

    folium.Marker(
        location=[latitude, longitude],
        popup=(
            f"Potential Spill Candidate - {severity}"
            "<br>Location entered manually"
        ),
        tooltip="Potential Candidate Location",
        icon=folium.Icon(
            color="red",
            icon="info-sign"
        )
    ).add_to(map_object)

    folium.Circle(
        location=[latitude, longitude],
        radius=500,
        color="red",
        fill=True,
        fill_opacity=0.2,
        tooltip="Illustrative 500 metre radius"
    ).add_to(map_object)

    return map_object
