import requests
import pandas as pd
import streamlit as st


API_BASE = "https://api.carbonintensity.org.uk"


@st.cache_data(show_spinner=True)
def fetch_regional_intensity(
    from_date: str, to_date: str, postcode: str
) -> pd.DataFrame:
    """Fetch regional carbon intensity data from the API for a given time range."""
    url = f"{API_BASE}/regional/intensity/{from_date}/{to_date}/postcode/{postcode}"
    headers = {"Accept": "application/json"}
    response = requests.get(url, headers=headers, timeout=5)
    # Use requests' built-in exception for non-2xx responses so callers can handle HTTPError specifically
    response.raise_for_status()
    return response.json()


def fetch_region(postcode: str) -> str:
    """Fetch DNO region from the API for a given postcode."""
    url = f"{API_BASE}/regional/postcode/{postcode}"
    headers = {"Accept": "application/json"}
    response = requests.get(url, headers=headers, timeout=5)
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
