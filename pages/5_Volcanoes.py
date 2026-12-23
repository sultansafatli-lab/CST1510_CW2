"""
pages/5_Volcanoes.py - Explore significant volcanic eruptions.

CW2 extension:
Provide an interactive dashboard for an independent
volcanic eruptions dataset.
"""

import sqlite3

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.session import require_login

st.set_page_config(
    page_title="Volcanic Eruption Analysis", 
    page_icon="🌋",
    layout="wide"
)
require_login()

st.title(":orange[Volcanic Eruption Analysis]")

st.write(
    "Explore historical significant volcanic eruptions "
    "from around the world."
)

# Connect to the database and load volcanic records.
conn = connect_database()

try:
    df = pd.read_sql_query("SELECT * FROM volcanoes", conn)

except (sqlite3.Error, pd.errors.DatabaseError):
    st.error(
        "Unable to load volcanic records from the database. "
        "Please return to the Home page and try again."
    )
    st.stop()

finally:
    conn.close()

# Check whether the dataset contains records.
if df.empty:
    st.info("No volcanic eruption records are available.")
    st.stop()

# Filter volcanic eruptions by country and volcano type.
st.sidebar.header("Volcanic eruption filters")

countries = sorted(df["country"].unique())
volcano_types = sorted(df["volcano_type"].unique())

selected_countries = st.sidebar.multiselect(
    "Country",
    countries,
    default=countries
)

selected_types = st.sidebar.multiselect(
    "Volcano type",
    volcano_types,
    default=volcano_types
)

# Determine the earliest and latest eruption years.
min_year = int(df["year"].min())
max_year = int(df["year"].max())

year_range = st.sidebar.slider(
    "Eruption year",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Apply all selected filters to the dataset.
df = df[
    df["country"].isin(selected_countries)
    & df["volcano_type"].isin(selected_types)
    & df["year"].between(year_range[0], year_range[1])
]

# Check whether any records match the selected filters.
if df.empty:
    st.warning("No volcanic eruption records match these filters.")
    st.stop()

# Display summary statistics for the filtered dataset.
c1, c2, c3 = st.columns(3)

c1.metric("Eruption records", len(df))
c2.metric("Countries", df["country"].nunique())

average_vei = df["vei"].mean()

if pd.isna(average_vei):
    c3.metric("Average VEI", "N/A")
else:
    c3.metric("Average VEI", round(average_vei, 2))

# Display the filtered volcanic eruption records.
st.subheader("Volcanic eruption records")
st.dataframe(df)

# Visualise the distribution of volcanic eruptions.
left, right = st.columns(2)

left.subheader("Eruptions by volcano type")
left.bar_chart(
    df["volcano_type"].value_counts(),
    color="#FF7849"
)

right.subheader("Top 10 countries by eruption records")
right.bar_chart(
    df["country"].value_counts().head(10),
    color="#FF7849"
)

# Display the geographical distribution of volcanic eruptions.
st.subheader("Geographical distribution")

locations = df[["latitude", "longitude"]].dropna()

if locations.empty:
    st.info("No geographical coordinates are available.")
else:
    st.map(locations)

st.caption(
    "This dataset contains historical significant volcanic eruptions "
    "and does not represent every eruption worldwide."
)