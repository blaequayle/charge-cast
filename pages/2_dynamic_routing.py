import sys
import os
import json
from urllib.parse import unquote_plus

import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium


# Get absolute path of project root (one folder above `pages/`)
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

from dataloader import fetch_region, fetch_lat_long_from_postcode
from utils import truncate_postcode


st.set_page_config(layout="wide")

query_params = st.query_params
postcodes_str = query_params.get("postcodes", "")

# postcode = st.text_input(
#     "What's the postcode of your fleet management site(s)?",
#     help="Enter your full postcode (separate by commas for multiple)",
# )

if postcodes_str:
    postcodes = [unquote_plus(p) for p in postcodes_str.split(",")]
else:
    st.info("Please enter a postcode to continue")
    st.stop()

vehicle_range = st.number_input(
    min_value=0,
    max_value=200,
    label="What is the average range of your EVs in kilometres?",
    value=150,
)


st.title("Routing Map")

postcode_region_mapping = {}
for postcode in postcodes:
    try:
        # we need the full postcode for geocode but the API accepts partial
        partial_postcode = truncate_postcode(postcode=postcode)
        region = fetch_region(postcode=partial_postcode)
        postcode_region_mapping[postcode] = region
    except Exception as e:
        st.error(f"Error fetching data from API: {e}")
        st.stop()

with open("data/clenergy-ev-locations.json") as f:
    ev_locations = json.load(f)
    ev_locations_df = pd.DataFrame(ev_locations["data"])

for postcode, region in postcode_region_mapping.items():
    st.subheader(f"Depot: {postcode}, DNO: {region}")
    depot_lat, depot_long = fetch_lat_long_from_postcode(postcode)
    map_centre = [depot_lat, depot_long]
    m = folium.Map(location=map_centre, zoom_start=7)
    folium.Marker(
        location=[depot_lat, depot_long],
        icon=folium.Icon(icon="warehouse", color="blue", prefix="fa"),
    ).add_to(m)
    folium.Circle(
        location=[depot_lat, depot_long],
        radius=vehicle_range * 1000 * 0.8,  # meters
        color="blue",
        fill=True,
        fill_opacity=0.3,
    ).add_to(m)
    for _, row in ev_locations_df.iterrows():
        latitude = row["coordinates"]["latitude"]
        longitude = row["coordinates"]["longitude"]
        folium.Marker(
            location=[latitude, longitude],
            popup=f"Postcode: {row.get('postal_code', 'Unknown')}",
            tooltip="Click for location details",
            icon=folium.Icon(
                icon="charging-station", color="green", prefix="fa"
            ),
        ).add_to(m)
    st_folium(m, width=700, height=500)
    st.text(
        "Radius represents 80% of stated vehicle range to adjust for real-world conditions."
    )
