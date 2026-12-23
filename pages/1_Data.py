"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.

CW2 improvement:
Use a shared utility function to handle database
errors when loading records.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_columns, search_records
from app_model.page_utils import load_records_safely
from app_model.session import require_login

st.set_page_config(
    page_title="Earthquake Data Explorer",
    page_icon="🌍",
    layout="wide"
)
require_login()

st.title(":green[Earthquake Data Explorer]")
conn = connect_database()

# Load records with consistent database error handling.
df = load_records_safely(conn)

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# slider
# Check that the filtered data contains valid magnitude values
if not df["mag"].dropna().empty:
    low = float(df["mag"].min())
    high = float(df["mag"].max())

    # Prevent slider errors when the minimum and maximum are equal
    if low < high:
        chosen = st.slider(
            "Magnitude range",
            low,
            high,
            (low, high)
        )

        # Filter earthquakes within the selected magnitude range
        df = df[df["mag"].between(*chosen)]

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()