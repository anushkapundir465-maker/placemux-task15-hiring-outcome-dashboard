"""
utils.py
--------
Shared utility functions for the PlaceMux Hiring Outcome Dashboard:
data loading (with caching), filtering, and export helpers.
"""

import io
import os

import pandas as pd
import streamlit as st

from data_generator import generate_dataset

DATA_PATH = os.path.join("data", "hiring_dataset.csv")

DATE_COLUMNS = ["Application Date", "Interview Date", "Offer Date", "Joining Date"]


@st.cache_data(show_spinner=False)
def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    """
    Load the hiring dataset from disk. If the file does not exist,
    automatically generate a realistic 30,000-record dataset first.

    Results are cached by Streamlit so the (potentially expensive)
    generation / parsing step only runs once per session.
    """
    if not os.path.exists(path):
        generate_dataset(path=path, n_records=30000)

    df = pd.read_csv(path)

    for col in DATE_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    return df


def apply_filters(
    df: pd.DataFrame,
    departments=None,
    recruiters=None,
    job_roles=None,
    statuses=None,
    date_range=None,
) -> pd.DataFrame:
    """
    Apply sidebar filter selections to the dataset and return the filtered
    DataFrame. All filters are optional; an empty / None selection means
    "no filtering on this dimension".
    """
    filtered = df.copy()

    if departments:
        filtered = filtered[filtered["Department"].isin(departments)]

    if recruiters:
        filtered = filtered[filtered["Recruiter"].isin(recruiters)]

    if job_roles:
        filtered = filtered[filtered["Job Role"].isin(job_roles)]

    if statuses:
        filtered = filtered[filtered["Status"].isin(statuses)]

    if date_range and len(date_range) == 2 and date_range[0] and date_range[1]:
        start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        filtered = filtered[
            (filtered["Application Date"] >= start) &
            (filtered["Application Date"] <= end)
        ]

    return filtered


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame to CSV bytes suitable for st.download_button."""
    return df.to_csv(index=False).encode("utf-8")


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame to XLSX bytes (via OpenPyXL) for download."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Hiring Data")
    return buffer.getvalue()


def format_currency(value: float) -> str:
    """Format a numeric salary value as an Indian-Rupee-style string."""
    if pd.isna(value):
        return "N/A"
    return f"₹{value:,.0f}"


def safe_divide(numerator: float, denominator: float) -> float:
    """Divide safely, returning 0 when the denominator is zero."""
    return (numerator / denominator) if denominator else 0.0
