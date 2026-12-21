"""
Test safe database record loading and error handling.
"""

import sqlite3

import pytest
import streamlit as st

from app_model.page_utils import load_records_safely
from app_model.schema import initialise_database


def test_load_records_successfully():
    """Check that records are returned when the database is valid."""

    conn = sqlite3.connect(":memory:")

    try:
        initialise_database(conn)

        df = load_records_safely(conn)

        assert not df.empty

    finally:
        conn.close()


def test_load_records_handles_database_error(monkeypatch):
    """Check that a missing table is handled safely."""

    conn = sqlite3.connect(":memory:")
    errors = []

    # Simulate Streamlit stopping the page.
    def fake_stop():
        raise RuntimeError("Page stopped")

    # Replace Streamlit functions during testing.
    monkeypatch.setattr(st, "error", errors.append)
    monkeypatch.setattr(st, "stop", fake_stop)

    try:
        # Check that the page stops when loading fails.
        with pytest.raises(RuntimeError, match="Page stopped"):
            load_records_safely(conn)

        # Check that an error message was displayed.
        assert len(errors) == 1
        assert "Unable to load records" in errors[0]

        # Check that the database connection was closed.
        with pytest.raises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")

    finally:
        conn.close()