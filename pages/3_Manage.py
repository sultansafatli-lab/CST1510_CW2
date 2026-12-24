"""
3_Manage.py - Manage geological hazard records.

CW2 improvements:
- Support CRUD operations for both datasets.
- Provide dataset-specific input validation.
- Preserve unknown volcanic VEI values.
- Handle database errors with user-friendly messages.
"""

import sqlite3

import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    add_record,
    delete_record,
    get_columns,
    update_record
)
from app_model.page_utils import load_records_safely
from app_model.session import require_login
from app_model.validation import (
    validate_earthquake_value,
    validate_volcano_value
)

st.set_page_config(
    page_title="Manage Records",
    page_icon="🛠️",
    layout="wide"
)

require_login()

st.title(":blue[Manage Geological Hazard Records]")

# ==========================================
# Dataset selection
# ==========================================

datasets = {
    "Earthquakes": "records",
    "Volcanic Eruptions": "volcanoes"
}

selected_dataset = st.selectbox(
    "Select dataset",
    list(datasets)
)

table = datasets[selected_dataset]

# Select the appropriate validation function.
if table == "records":
    validate_value = validate_earthquake_value
else:
    validate_value = validate_volcano_value

# Define numerical attributes explicitly so that input
# fields remain correct even when a dataset is empty.
integer_columns = {
    "event_id", "year", "significance", "tsunami"
}

decimal_columns = {
    "mag", "depth_km", "elevation_m",
    "latitude", "longitude"
}


def record_input(column, key):
    """Display an input widget appropriate for the attribute."""

    # Allow unknown VEI values to be stored as NULL.
    if column == "vei":
        return st.selectbox(
            "vei",
            [None, 0, 1, 2, 3, 4, 5, 6, 7, 8],
            format_func=lambda value: (
                "Unknown" if value is None else str(value)
            ),
            key=key
        )

    # Display integer input fields.
    if column in integer_columns:
        default = 1 if column == "event_id" else 0

        return st.number_input(
            column,
            value=default,
            step=1,
            key=key
        )

    # Display decimal input fields.
    if column in decimal_columns:
        return st.number_input(
            column,
            value=0.0,
            key=key
        )

    # Display text input fields for descriptive attributes.
    return st.text_input(column, key=key)


# ==========================================
# Database connection and record preview
# ==========================================

conn = connect_database()

try:
    # Load records from the selected dataset.
    df = load_records_safely(conn, table=table)
    columns = get_columns(conn, table=table)

    st.metric("Total records", len(df))

    # Display row IDs to help users identify records.
    st.subheader("Current records")
    st.dataframe(df)

    add_tab, edit_tab, delete_tab = st.tabs([
        "Add a row",
        "Edit a value",
        "Delete a row"
    ])

    # ==========================================
    # Create operation
    # ==========================================

    with add_tab:
        with st.form(f"{table}_add_form"):
            values = {}

            # Generate input fields for the selected dataset.
            for column in columns:
                values[column] = record_input(
                    column,
                    key=f"{table}_add_{column}"
                )

            if st.form_submit_button("Add row"):
                try:
                    # Validate every attribute before insertion.
                    for column, value in values.items():
                        validate_value(column, value)

                    add_record(conn, values, table=table)

                    st.success("Row added successfully.")

                except ValueError as error:
                    st.error(str(error))

                except sqlite3.IntegrityError:
                    conn.rollback()
                    st.error(
                        "Unable to add the record. "
                        "Check that its event ID is unique."
                    )

    # ==========================================
    # Update operation
    # ==========================================

    with edit_tab:
        if df.empty:
            st.info("There are no records to edit.")

        else:
            row_id = st.number_input(
                "Row ID to edit",
                min_value=1,
                step=1,
                key=f"{table}_edit_id"
            )

            column = st.selectbox(
                "Column to change",
                columns,
                key=f"{table}_edit_column"
            )

            new_value = record_input(
                column,
                key=f"{table}_edit_{column}"
            )

            if st.button("Save change"):
                try:
                    # Validate the replacement value.
                    validate_value(column, new_value)

                    if update_record(
                        conn,
                        int(row_id),
                        column,
                        new_value,
                        table=table
                    ):
                        st.success("Record updated successfully.")

                    else:
                        st.error("No record has that row ID.")

                except ValueError as error:
                    st.error(str(error))

                except sqlite3.IntegrityError:
                    conn.rollback()
                    st.error(
                        "Unable to update the record. "
                        "Check that its event ID is unique."
                    )

    # ==========================================
    # Delete operation
    # ==========================================

    with delete_tab:
        if df.empty:
            st.info("There are no records to delete.")

        else:
            delete_id = st.number_input(
                "Row ID to delete",
                min_value=1,
                step=1,
                key=f"{table}_delete_id"
            )

            # Require confirmation before deleting a record.
            sure = st.checkbox(
                "Yes, delete it for good",
                key=f"{table}_delete_confirm"
            )

            if st.button("Delete row", disabled=not sure):
                if delete_record(
                    conn,
                    int(delete_id),
                    table=table
                ):
                    st.success("Record deleted successfully.")

                else:
                    st.error("No record has that row ID.")

    st.caption(
        "The record preview updates on the next page interaction."
    )

except sqlite3.Error:
    conn.rollback()
    st.error("A database error occurred. Please try again.")

finally:
    # Ensure the database connection is always closed.
    conn.close()
