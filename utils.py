import numpy as np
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


def haversine(lat1, lon1, lat2, lon2):
    """ "Returns distance between a pair of lat, longs in km"""
    R = 6371  # Earth radius in km
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    c = 2 * np.arcsin(np.sqrt(a))
    return R * c
