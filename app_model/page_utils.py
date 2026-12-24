"""
page_utils.py - Shared utility functions for Streamlit pages.

CW2 improvements:
- Provide consistent database error handling across
  protected pages.
- Support earthquake and volcanic eruption records.
"""

import sqlite3
import pandas as pd
import streamlit as st

from app_model.records import TABLE, get_all_records


def load_records_safely(conn, table=TABLE):
    """Load records or stop the page if a database error occurs."""

    try:
        # Retrieve records from the selected dataset table.
        return get_all_records(conn, table=table)

    except (sqlite3.Error, pd.errors.DatabaseError):
        # Close the connection before stopping the page.
        conn.close()

        # Display a user-friendly error message.
        st.error(
            "Unable to load records from the database. "
            "Please return to the Home page and try again."
        )

        st.stop()
