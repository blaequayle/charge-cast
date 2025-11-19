import requests
import pandas as pd
import streamlit as st


API_BASE = "https://chargecast-backend.onrender.com/api/v1/carbon/regional"


@st.cache_data(show_spinner=True)
def fetch_forecasted_48hr_regional_intensity(
    postcode: str,
) -> pd.DataFrame:
    """Fetch regional carbon intensity data from the API for a given time range."""
    url = f"{API_BASE}/forecast-48h/"
    headers = {"Accept": "application/json"}
    params = {"postcode": postcode}
    response = requests.get(url, headers=headers, params=params, timeout=5)
    # Use requests' built-in exception for non-2xx responses so callers can handle HTTPError specifically
    response.raise_for_status()
    return response.json()


def fetch_region(postcode: str) -> str:
    """Fetch DNO region from the API for a given postcode."""
    url = f"{API_BASE}/current-30m"
    headers = {"Accept": "application/json"}
    params = {"postcode": postcode}
    response = requests.get(url, headers=headers, params=params, timeout=5)
    # Use requests' built-in exception for non-2xx responses so callers can handle HTTPError specifically
    response.raise_for_status()
    return response.json()["data"][0]["shortname"]


def fetch_lat_long_from_postcode(postcode: str) -> tuple[float, float]:
    """Fetch DNO region from the API for a given postcode."""
    postcode = postcode.replace(" ", "")
    url = f"https://api.postcodes.io/postcodes/{postcode}"
    headers = {"Accept": "application/json"}
    response = requests.get(url, headers=headers, timeout=5)
    # Use requests' built-in exception for non-2xx responses so callers can handle HTTPError specifically
    response.raise_for_status()
    return (
        response.json()["result"]["latitude"],
        response.json()["result"]["longitude"],
    )
