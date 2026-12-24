
"""
test_volcano_crud.py - Test volcanic eruption record operations.

CW2 improvements:
- Verify CRUD operations for volcanic eruption records.
- Ensure earthquake records remain unaffected.
- Prevent duplicate volcanic event IDs.
- Verify that unknown VEI values are preserved.
"""

import sqlite3

import pandas as pd
import pytest

from app_model.schema import initialise_database
from app_model.records import (
    add_record,
    get_all_records,
    count_records,
    search_records,
    update_record,
    delete_record
)


@pytest.fixture
def conn():
    """Create an independent in-memory database for each test."""

    database = sqlite3.connect(":memory:")

    try:
        initialise_database(database)
        yield database

    finally:
        database.close()


def make_volcano():
    """Return a sample volcanic eruption record for testing."""

    return {
        "event_id": 999999,
        "year": 2026,
        "name": "Test Volcano",
        "country": "Japan",
        "volcano_type": "Stratovolcano",
        "elevation_m": 1500,
        "vei": 4,
        "latitude": 35.5,
        "longitude": 138.5
    }


# ==========================================
# Volcanic eruption CRUD tests
# ==========================================

def test_add_volcano(conn):
    """Verify that a volcanic eruption record can be added."""

    original_count = count_records(conn, "volcanoes")

    add_record(conn, make_volcano(), "volcanoes")

    assert count_records(conn, "volcanoes") == original_count + 1


def test_read_volcano(conn):
    """Verify that an inserted volcanic record can be retrieved."""

    add_record(conn, make_volcano(), "volcanoes")

    df = get_all_records(conn, "volcanoes")
    record = df[df["event_id"] == 999999].iloc[0]

    assert record["name"] == "Test Volcano"
    assert record["vei"] == 4


def test_search_volcano(conn):
    """Verify that volcanic records can be searched."""

    add_record(conn, make_volcano(), "volcanoes")

    results = search_records(
        conn, "name", "Test Volcano", "volcanoes"
    )

    assert len(results) == 1


def test_update_volcano(conn):
    """Verify that an existing volcanic record can be updated."""

    add_record(conn, make_volcano(), "volcanoes")

    df = get_all_records(conn, "volcanoes")
    row_id = int(df[df["event_id"] == 999999].iloc[0]["row_id"])

    # Update the eruption intensity.
    assert update_record(conn, row_id, "vei", 5, "volcanoes") == 1

    df = get_all_records(conn, "volcanoes")
    record = df[df["event_id"] == 999999].iloc[0]

    assert record["vei"] == 5


def test_delete_volcano(conn):
    """Verify that a volcanic record can be deleted."""

    add_record(conn, make_volcano(), "volcanoes")

    df = get_all_records(conn, "volcanoes")
    row_id = int(df[df["event_id"] == 999999].iloc[0]["row_id"])

    assert delete_record(conn, row_id, "volcanoes") == 1

    df = get_all_records(conn, "volcanoes")

    assert 999999 not in df["event_id"].values


# ==========================================
# Data integrity and security tests
# ==========================================

def test_duplicate_event_id(conn):
    """Verify that duplicate event IDs are rejected."""

    add_record(conn, make_volcano(), "volcanoes")

    with pytest.raises(sqlite3.IntegrityError):
        add_record(conn, make_volcano(), "volcanoes")

    conn.rollback()


def test_duplicate_event_id_update(conn):
    """Verify that updating an event ID cannot create a duplicate."""

    add_record(conn, make_volcano(), "volcanoes")

    df = get_all_records(conn, "volcanoes")

    existing_id = int(df.iloc[0]["event_id"])
    row_id = int(df[df["event_id"] == 999999].iloc[0]["row_id"])

    with pytest.raises(sqlite3.IntegrityError):
        update_record(
            conn, row_id, "event_id", existing_id, "volcanoes"
        )

    conn.rollback()


def test_unknown_vei_storage(conn):
    """Verify that unknown VEI values are stored as NULL."""

    values = make_volcano()
    values["vei"] = None

    add_record(conn, values, "volcanoes")

    df = get_all_records(conn, "volcanoes")
    record = df[df["event_id"] == 999999].iloc[0]

    assert pd.isna(record["vei"])


def test_dataset_isolation(conn):
    """Verify that volcanic CRUD does not modify earthquake records."""

    earthquakes_before = get_all_records(conn)

    add_record(conn, make_volcano(), "volcanoes")

    df = get_all_records(conn, "volcanoes")
    row_id = int(df[df["event_id"] == 999999].iloc[0]["row_id"])

    update_record(conn, row_id, "vei", 5, "volcanoes")
    delete_record(conn, row_id, "volcanoes")

    earthquakes_after = get_all_records(conn)

    # Compare earthquake records before and after volcanic CRUD.
    pd.testing.assert_frame_equal(
        earthquakes_before, earthquakes_after
    )


def test_unauthorized_table(conn):
    """Verify that unsupported database tables cannot be accessed."""

    with pytest.raises(ValueError):
        get_all_records(conn, "users")


def test_invalid_volcano_column(conn):
    """Verify that invalid volcanic column names are rejected."""

    with pytest.raises(ValueError):
        update_record(conn, 1, "mag", 5, "volcanoes")
