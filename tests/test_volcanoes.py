"""Tests for volcanic eruption data processing and storage."""

import sqlite3

import pandas as pd

from app_model.volcanoes import VolcanoData
from app_model.schema import initialise_database, records_table_exists

def test_load_volcano_data():
    """Verify that the original dataset loads correctly."""

    volcanoes = VolcanoData()
    df = volcanoes.load_data()

    assert df.shape == (903, 61)

def test_clean_volcano_data():
    """Verify column selection and record preservation."""

    volcanoes = VolcanoData()
    volcanoes.load_data()
    df = volcanoes.clean_data()

    expected_columns = [
        "event_id",
        "year",
        "name",
        "country",
        "volcano_type",
        "elevation_m",
        "vei",
        "latitude",
        "longitude"
    ]

    assert df.shape == (903, 9)
    assert list(df.columns) == expected_columns

def test_missing_vei_preserved():
    """Verify that cleaning preserves missing VEI values."""

    volcanoes = VolcanoData()
    raw_df = volcanoes.load_data()

    missing_before = raw_df["VEI"].isna().sum()

    clean_df = volcanoes.clean_data()

    missing_after = clean_df["vei"].isna().sum()

    assert missing_before == missing_after

def test_save_volcano_data(tmp_path):
    """Verify that the cleaned dataset is saved correctly."""

    volcanoes = VolcanoData()
    volcanoes.load_data()
    clean_df = volcanoes.clean_data()

    output_path = tmp_path / "volcanoes.csv"

    volcanoes.save_data(output_path)

    assert output_path.exists()

    saved_df = pd.read_csv(output_path)

    assert saved_df.shape == clean_df.shape
    assert list(saved_df.columns) == list(clean_df.columns)

def test_volcano_database_initialisation():
    """Verify that volcanic records are imported into SQLite."""

    conn = sqlite3.connect(":memory:")

    try:
        initialise_database(conn)

        assert records_table_exists(conn, "volcanoes")

        df = pd.read_sql_query("SELECT * FROM volcanoes", conn)

        assert df.shape == (903, 9)
        assert df["vei"].isna().sum() == 157

    finally:
        conn.close()

def test_volcano_records_not_overwritten():
    """Verify that initialization preserves existing volcanic records."""

    conn = sqlite3.connect(":memory:")

    try:
        initialise_database(conn)

        # Delete one volcanic eruption record.
        conn.execute(
            "DELETE FROM volcanoes WHERE event_id = ?",
            (1,)
        )
        conn.commit()

        # Initialize the database again.
        initialise_database(conn)

        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM volcanoes")

        assert cur.fetchone()[0] == 902

    finally:
        conn.close()