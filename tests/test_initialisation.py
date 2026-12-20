"""
CW2 improvement:
Tests for automatic database initialisation and
preservation of existing earthquake records.
"""

import sqlite3

import pytest

from app_model.schema import initialise_database, records_table_exists
from app_model.records import count_records, delete_record, get_all_records


def test_fresh_database_initialisation():
    """Check that earthquake records are imported into a fresh database."""

    conn = sqlite3.connect(":memory:")

    try:
        assert not records_table_exists(conn)

        initialise_database(conn)

        assert records_table_exists(conn)
        assert count_records(conn) > 0
    finally:
        conn.close()


def test_existing_records_are_preserved():
    """Check that initialisation does not overwrite existing records."""

    conn = sqlite3.connect(":memory:")

    try:
        initialise_database(conn)

        original_count = count_records(conn)

        # Delete one record to simulate a user's modification.
        records = get_all_records(conn)
        row_id = int(records.iloc[0]["row_id"])
        delete_record(conn, row_id)

        # Initialise the database again.
        initialise_database(conn)

        # The deleted record should not be restored.
        assert count_records(conn) == original_count - 1
    finally:
        conn.close()


def test_missing_dataset_is_handled(tmp_path):
    """Check that a missing CSV raises an informative error."""

    conn = sqlite3.connect(":memory:")

    try:
        missing_csv = tmp_path / "missing.csv"

        with pytest.raises(FileNotFoundError):
            initialise_database(conn, missing_csv)
    finally:
        conn.close()