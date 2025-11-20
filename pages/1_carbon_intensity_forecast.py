import os
import sys
from urllib.parse import unquote_plus

import pandas as pd
import plotly.express as px
import streamlit as st

# Get absolute path of project root (one folder above `pages/`)
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

from dataloader import fetch_forecasted_48hr_regional_intensity

from utils import (
    convert_regional_intensity_to_df,
)

st.set_page_config(layout="wide")

# Extract the data passed from our React app
# query_params = st.query_params
# postcodes_str = query_params.get("postcodes", "")
postcodes_str = "SW19+8BU"
if postcodes_str:
    postcodes = [unquote_plus(p) for p in postcodes_str.split(",")]
    postcodes_trunc = [p.strip().split(" ")[0] for p in postcodes]
else:
    st.info("Please enter a postcode to continue")
    st.stop()

df_intensity_all_regions = pd.DataFrame()
for postcode in postcodes_trunc:
    try:
        response = fetch_forecasted_48hr_regional_intensity(postcode=postcode)
    except Exception as e:
        st.error(f"Error fetching data from API: {e}")
        st.stop()

    df = convert_regional_intensity_to_df(response)

    df_intensity_all_regions = pd.concat(
        [df_intensity_all_regions, df], ignore_index=True
    )

# summary stats for all regions section

st.subheader("Summary statistics")

df_stats = df_intensity_all_regions.groupby("postcode").agg(
    current=("intensity_forecast", "first"),
    mean=("intensity_forecast", "mean"),
    max=("intensity_forecast", "max"),
    min=("intensity_forecast", "min"),
    range=("intensity_forecast", lambda x: x.max() - x.min()),
)
df_stats = (
    df_stats.sort_values(by="mean", ascending=True)
    .rename(
        columns={
            "current": "Current Intensity",
            "mean": "Mean Intensity",
            "max": "Max Intensity",
            "min": "Min Intensity",
            "range": "Range over period",
        },
    )
    .rename_axis("Postcode")
)
st.dataframe(df_stats)

# forecasted intensity section
st.subheader("2 day look ahead")

selected_postcode = st.multiselect(
    "Display forecasted intensity for:",
    postcodes_trunc,
    default=postcodes_trunc,
)
on = st.toggle("View 2025 NESO Carbon Intensity Thresholds")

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

# Control whether carbon intensity thresholds are appearing or not
if on:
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
        line_width=2,
        line_dash="dot",
        line_color="#F58518",
        annotation_text="Moderate",
        annotation_position="bottom right",
    )
    fig.add_hline(
        y=250,
        line_width=2,
        line_dash="dot",
        line_color="#E45756",
        annotation_text="High",
        annotation_position="bottom right",
    )

st.plotly_chart(fig, width="stretch")
st.text("Source: National Grid ESO Carbon Intensity API.")

# grid mix for specific region section
selected_postcode = st.selectbox(
    "Display grid mix for:",
    tuple(postcodes_trunc),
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
