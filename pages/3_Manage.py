"""
pages/3_Manage.py - Week 11: add, edit and delete rows.

CW2 improvements:
- Use a shared utility function to handle database
  errors when loading records.
- Validate earthquake values before adding or
  updating records.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_columns, update_record
from app_model.page_utils import load_records_safely
from app_model.session import require_login

from app_model.validation import validate_earthquake_value

st.set_page_config(
    page_title="Manage Earthquake Records", 
    page_icon="🛠️",
    layout="wide"
)
require_login()

st.title(":green[Manage Earthquake Records]")
conn = connect_database()

# Load records with consistent database error handling.
df = load_records_safely(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):
            try:
                # Validate every attribute before inserting the record.
                for column, value in values.items():
                    validate_earthquake_value(column, value)

                
                add_record(conn, values)
                st.success("Row added.")

            except ValueError as error:
                st.error(str(error))

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        try:
            # Validate the new value before updating the record.
            validate_earthquake_value(column, new_value)

            if update_record(conn, int(row_id), column, new_value):
                st.success("Updated.")
            else:
                st.error("No row has that id.")

        except ValueError as error:
            st.error(str(error))

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()