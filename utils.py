import pandas as pd
import streamlit as st


#### data transformation functions ####


def convert_regional_intensity_to_df(data: dict) -> pd.DataFrame:
    """Convert regional carbon intensity JSON data to a pandas DataFrame."""
    region = data["data"]["shortname"]
    postcode = data["data"]["postcode"]
    df = pd.json_normalize(data["data"]["data"], sep="_")
    # Expand the generationmix column into rows
    df_exploded = df.explode("generationmix").reset_index(drop=True)
    # Normalize the dictionary in the 'generationmix' column
    df_normalised = pd.concat(
        [
            df_exploded.drop(columns=["generationmix"]),
            pd.json_normalize(df_exploded["generationmix"]),
        ],
        axis=1,
    )
    df_normalised[["from", "to"]] = df_normalised[["from", "to"]].apply(
        pd.to_datetime, format="ISO8601", errors="coerce"
    )
    df_normalised["region"], df_normalised["postcode"] = region, postcode
    return df_normalised


def truncate_postcode(postcode: str) -> str:
    """Truncate a full postcode to its outward code."""
    if " " in postcode:
        return postcode.split(" ")[0]
    if len(postcode) == 5:
        return postcode[:2]
    elif len(postcode) == 6:
        return postcode[:3]
    else:
        return postcode[:4]


#### data analysis functions ####


def calculate_intensity_summary_statistics(
    df: pd.DataFrame,
) -> tuple[float, float, float, float]:
    """Calculate mean, max, min, and current intensity from the intensity dataframe for a single postcode."""
    mean_intensity = df["intensity_forecast"].mean()
    max_intensity = df["intensity_forecast"].max()
    min_intensity = df["intensity_forecast"].min()
    current_intensity = df["intensity_forecast"].iloc[0]
    return current_intensity, mean_intensity, max_intensity, min_intensity


#### UI components ####


def tile(label, value, bottom_space=20):
    st.container().markdown(
        f"""
        <div style="
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0px 3px 8px rgba(0,0,0,0.12);
            text-align: center;
            margin-bottom: {bottom_space}px;
        ">
            <p style="margin:0; color:#555;">{label}</p>
            <h2 style="margin:0; font-size:2rem;">{value}</h2>
        </div>
    """,
        unsafe_allow_html=True,
    )
