import sys
import os
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Get absolute path of project root (one folder above `pages/`)
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

from dataloader import fetch_regional_intensity
from utils import (
    convert_regional_intensity_to_df,
    calculate_intensity_summary_statistics,
    tile,
)

TODAY = datetime.today()

st.set_page_config(layout="wide")

from_date = TODAY.strftime("%Y-%m-%dT%H:%MZ")
to_date = (TODAY + timedelta(days=2)).strftime("%Y-%m-%dT%H:%MZ")
postcode = st.text_input(
    "Enter the first part of postcodes (separate by commas for multiple)", ""
)

if postcode:
    postcodes = [p.strip() for p in postcode.split(",")]
else:
    st.info("Please enter a postcode to continue")
    st.stop()

#### need to do this for each region
df_intensity_all_regions = pd.DataFrame()
for postcode in postcodes:
    try:
        response = fetch_regional_intensity(
            from_date=from_date, to_date=to_date, postcode=postcode
        )
    except Exception as e:
        st.error(f"Error fetching data from API: {e}")
        st.stop()

    df = convert_regional_intensity_to_df(response)

    df_intensity_all_regions = pd.concat(
        [df_intensity_all_regions, df], ignore_index=True
    )

#### need to calculate summary stats for single region
selected_postcode = st.selectbox(
    "Display intensity statistics for:",
    tuple(postcodes),
)
df_intensity_single_region = df_intensity_all_regions[
    df_intensity_all_regions["postcode"] == selected_postcode
]
current_intensity, mean_intensity, max_intensity, min_intensity = (
    calculate_intensity_summary_statistics(df_intensity_single_region)
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    tile("Current Intensity", f"{current_intensity:.0f} gCO2e/kWh")
with col2:
    tile("48-Hour Forecast Mean", f"{mean_intensity:.0f} gCO2e/kWh")
with col3:
    tile("48-Hour Forecast Max", f"{max_intensity:.0f} gCO2e/kWh")
with col4:
    tile("48-Hour Forecast Min", f"{min_intensity:.0f} gCO2e/kWh")


st.subheader("2 day look ahead for your location(s)")

selected_postcode = st.multiselect(
    "Display forecasted intensity for:",
    postcodes,
)
fig = px.line(
    df_intensity_all_regions[
        df_intensity_all_regions["postcode"].isin(selected_postcode)
    ],
    x="from",
    y="intensity_forecast",
    line_group="postcode",
    color="postcode",
    labels={
        "from": "Date",
        "intensity_forecast": "gCO2e/kWh",
        "postcode": "Postcode",
    },
    title="Regional Carbon Intensity Forecast",
)

fig.add_hline(
    y=29,
    line_width=2,
    line_dash="dot",
    line_color="#54A24B",
    annotation_text="Very Low",
    annotation_position="bottom right",
)
fig.add_hline(
    y=99,
    line_width=2,
    line_dash="dot",
    line_color="#EECA3B",
    annotation_text="Low",
    annotation_position="bottom right",
)
fig.add_hline(
    y=179,
    line_width=3,
    line_dash="dot",
    line_color="#F58518",
    annotation_text="Moderate",
    annotation_position="bottom right",
)
fig.add_hline(
    y=250,
    line_width=3,
    line_dash="dot",
    line_color="#E45756",
    annotation_text="High",
    annotation_position="bottom right",
)

st.plotly_chart(fig, width="stretch")
st.text(
    "Source: National Grid ESO Carbon Intensity API. Thresholds are for 2025 based on the NESO CI National Methodology v2"
)

selected_postcode = st.selectbox(
    "Display grid mix for:",
    tuple(postcodes),
)
df_intensity_single_region = df_intensity_all_regions[
    df_intensity_all_regions["postcode"] == selected_postcode
]
df_single_region_grid_mix = (
    df_intensity_single_region[["from", "to", "fuel", "perc"]]
    .sort_values(by=["from", "fuel"])
    .reset_index(drop=True)
)

fig = px.area(
    df_single_region_grid_mix,
    x="from",
    y="perc",
    color="fuel",
    labels={"from": "Date", "perc": "Percentage (%)", "fuel": "Fuel Type"},
    title=f"Regional Grid Mix Forecast for {selected_postcode}",
)

st.plotly_chart(fig, width="stretch")
st.text("Source: National Grid ESO Carbon Intensity API")
