import json
import os
import sys
from urllib.parse import unquote_plus

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

# Get absolute path of project root (one folder above `pages/`)
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

from dataloader import (
    fetch_lat_long_from_postcode,
    fetch_region,
    fetch_forecasted_48hr_regional_intensity,
)
from utils import truncate_postcode, haversine, convert_regional_intensity_to_df

st.set_page_config(layout="wide")

# Extract the data passed from our React app
# query_params = st.query_params
# postcodes_str = query_params.get("postcodes", "")
postcodes_str = "B33+8TH, SW19+8BU"
if postcodes_str:
    postcodes = [unquote_plus(p.strip()) for p in postcodes_str.split(",")]
    print(postcodes)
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
        # we need the full postcode for geocode but the NESO API requires partial
        partial_postcode = truncate_postcode(postcode=postcode)
        region = fetch_region(postcode=partial_postcode)
        postcode_region_mapping[postcode] = region
    except Exception as e:
        st.error(f"Error fetching data from API: {e}")
        st.stop()

    # underlying data processed and formatted in ev-charger-location notebook
    ev_locations = pd.read_csv(
        "data/charger_locations/ev_charger_locations_compiled.csv"
    )

for postcode, region in postcode_region_mapping.items():
    col1, col2 = st.columns(2)
    with col1:
        st.subheader(f"Depot: {postcode}, DNO: {region}")
        depot_lat, depot_long = fetch_lat_long_from_postcode(postcode)
        map_centre = [depot_lat, depot_long]
        ev_locations["distance_km"] = haversine(
            ev_locations["latitude"], ev_locations["longitude"], depot_lat, depot_long
        )
        # filter dataframe down to help with rendering
        within_range = ev_locations[ev_locations["distance_km"] < vehicle_range]
        # set map centre
        m = folium.Map(location=map_centre, zoom_start=8)
        folium.Marker(
            location=[depot_lat, depot_long],
            icon=folium.Icon(icon="warehouse", color="blue", prefix="fa"),
        ).add_to(m)
        # add location of depot
        folium.Circle(
            location=[depot_lat, depot_long],
            radius=vehicle_range * 1000 * 0.8,  # meters
            color="blue",
            fill=True,
            fill_opacity=0.3,
        ).add_to(m)
        # add each charger to the map
        for _, row in within_range.iterrows():
            latitude, longitude = row["latitude"], row["longitude"]
            folium.Marker(
                location=[latitude, longitude],
                popup=f"Location: {row['location']}, Operator: {row['operator_name']}",
                tooltip="Click for location & operator details",
                icon=folium.Icon(icon="charging-station", color="green", prefix="fa"),
            ).add_to(m)
        st_folium(m, width=700, height=500)
        st.text(
            "Radius represents 80% of stated vehicle range to adjust for real-world conditions."
        )

    with col2:
        # determine lowest intensity charging locations for next 24 hour period
        nearest = ev_locations.nsmallest(100, "distance_km")
        regional_mean_intensity_cache = {}
        postcode_region_mapping = {}
        for i, row in nearest.iterrows():
            if row["postcode"]:
                postcode_trunc = row["postcode"].strip().split(" ")[0].strip()
                region = fetch_region(postcode=partial_postcode)
                postcode_region_mapping[row["postcode"]] = region
                if region not in regional_mean_intensity_cache:
                    response = fetch_forecasted_48hr_regional_intensity(
                        postcode=postcode
                    )
                    df = convert_regional_intensity_to_df(response)
                    # take first day of 30 minute forecast values
                    df_f = (
                        df[["from", "to", "intensity_forecast"]]
                        .drop_duplicates()
                        .sort_values(by="from", ascending=False)
                        .head(48)
                    )
                    regional_mean_intensity_cache[region] = df_f[
                        "intensity_forecast"
                    ].mean()

        nearest["region"] = nearest["postcode"].map(postcode_region_mapping)
        nearest["mean_24hr_intensity"] = nearest["region"].map(
            regional_mean_intensity_cache
        )
        nearest = nearest.sort_values(
            ["mean_24hr_intensity", "distance_km"], ascending=True
        ).head(3)

        st.subheader("Optimal charging locations")
        st.dataframe(
            nearest[
                [
                    "postcode",
                    "operator_name",
                    "distance_km",
                    "mean_24hr_intensity",
                ]
            ]
            .rename(
                columns={
                    "postcode": "Postcode",
                    "operator_name": "Operator Name",
                    "mean_24hr_intensity": "Average 24hr intensity",
                    "distance_km": "Distance (km from depot)",
                }
            )
            .set_index("Postcode")
        )
