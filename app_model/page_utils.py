"""
page_utils.py - Shared utility functions for Streamlit pages.

CW2 improvement:
Provide consistent database error handling when
loading records across protected pages.
"""

import sqlite3
import pandas as pd
import streamlit as st

from app_model.records import get_all_records


def load_records_safely(conn):
    """Load records or stop the page if a database error occurs."""

    try:
        return get_all_records(conn)

    except (sqlite3.Error, pd.errors.DatabaseError):
        # Close the connection before stopping the page.
        conn.close()

        # Display a user-friendly error message.
        st.error(
            "Unable to load records from the database. "
            "Please return to the Home page and try again."
        )

        st.stop()