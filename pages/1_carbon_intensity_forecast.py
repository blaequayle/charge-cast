import sys
import os
from datetime import datetime, timedelta

import streamlit as st
import plotly.express as px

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
postcode = st.text_input("Enter the first part of your postcode", "")

if not postcode:
    st.info("Please enter a postcode to continue")
    st.stop()

try:
    response = fetch_regional_intensity(
        from_date=from_date, to_date=to_date, postcode=postcode
    )
except Exception as e:
    st.error(f"Error fetching data from API: {e}")
    st.stop()

df_regional = convert_regional_intensity_to_df(response)
df_regional_intensity = df_regional[
    ["from", "to", "intensity_forecast"]
].drop_duplicates()

current_intensity, mean_intensity, max_intensity, min_intensity = (
    calculate_intensity_summary_statistics(df_regional_intensity)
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


df_regional_grid_mix = (
    df_regional[["from", "to", "fuel", "perc"]]
    .sort_values(by=["from", "fuel"])
    .reset_index(drop=True)
)

st.subheader(f"2 day look ahead for your location(s): {postcode}")

fig = px.line(
    df_regional_intensity,
    x="from",
    y="intensity_forecast",
    labels={"from": "Date", "intensity_forecast": "gCO2e/kWh"},
    title="Regional Carbon Intensity Forecast",
)

st.plotly_chart(fig, width="stretch")
st.text("Source: National Grid ESO Carbon Intensity API")

fig = px.area(
    df_regional_grid_mix,
    x="from",
    y="perc",
    color="fuel",
    labels={"from": "Date", "perc": "Percentage (%)", "fuel": "Fuel Type"},
    title="Regional Grid Mix Forecast",
)
st.plotly_chart(fig, width="stretch")
st.text("Source: National Grid ESO Carbon Intensity API")
