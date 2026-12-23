"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

CW2 improvements:
- Use a shared utility function to handle database
  errors when loading records.
- Apply consistent earthquake-specific chart colors.
"""

# Research question:
# Is there a relationship between earthquake depth and magnitude?
# Answer (based on the initial dashboard results):
# Based on the scatter plot and the obtained Pearson correlation
# coefficient of 0.195, we can observe that there is a very weak
# positive linear relationship between earthquake depth and magnitude.
# Although the magnitude tends to increase slightly with depth,
# the relationship is not strong enough to consider depth alone
# a reliable predictor of earthquake magnitude. Furthermore, most
# of the earthquakes in the dataset occurred at relatively shallow
# depths, with varying magnitudes.


import streamlit as st

from app_model.db import connect_database
from app_model.page_utils import load_records_safely
from app_model.session import require_login

EARTHQUAKE_COLOR = "#2CB1A1"

st.set_page_config(
    page_title="Earthquake Analysis",
    page_icon="📊",
    layout="wide"
)
require_login()

st.title(":green[Earthquake Analysis]")
conn = connect_database()

# Load records with consistent database error handling.
df = load_records_safely(conn)

conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)

left.subheader(f"Rows per {category}")
left.bar_chart(
    df[category].value_counts(),
    color=EARTHQUAKE_COLOR
)

right.subheader(f"Average {value} per {category}")
right.bar_chart(
    df.groupby(category)[value].mean(),
    color=EARTHQUAKE_COLOR
)

st.subheader(f"Every row: {value}")
st.line_chart(
    df[value].reset_index(drop=True),
    color=EARTHQUAKE_COLOR        
)

# relationship between earthquake depth and magnitude
st.subheader("Relationship between earthquake depth and magnitude")

# Remove records with missing depth or magnitude values
earthquakes = df[["depth_km", "mag"]].dropna()

# Display the relationship using a scatter plot
st.scatter_chart(
    earthquakes,
    x="depth_km",
    y="mag",
    x_label="Depth (km)",
    y_label="Magnitude",
    color=EARTHQUAKE_COLOR
)

# Calculate the Pearson correlation coefficient
correlation = earthquakes["depth_km"].corr(earthquakes["mag"])

st.metric("Pearson correlation coefficient", round(correlation, 3))

# Interpret the correlation coefficient
if correlation != correlation:
    st.info("Insufficient variation or data to calculate correlation.")
elif abs(correlation) < 0.2:
    st.write("There is little to no linear relationship between depth and magnitude.")
elif correlation > 0:
    st.write("There is a positive linear relationship between depth and magnitude.")
else:
    st.write("There is a negative linear relationship between depth and magnitude.")