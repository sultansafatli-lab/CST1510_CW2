"""
schema.py - Week 10: create the tables.

CW2 improvement:
Extended to support automatic database initialization
without overwriting existing earthquake records.
"""
from pathlib import Path

from app_model.records import TABLE, load_csv

# Location of the earthquake dataset.
CSV_PATH = Path(__file__).resolve().parent.parent / "DATA" / "raw.csv"

def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user'
        )
    """)
    conn.commit()


def records_table_exists(conn):
    """Check whether the records table exists."""

    cur = conn.cursor()

    # Query SQLite's internal schema to check for the records table.
    cur.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name = ?",
        (TABLE,)
    )

    # Return True if the table exists, otherwise False.
    return cur.fetchone() is not None

def initialise_database(conn, csv_path=CSV_PATH):
    """Initialise the database without overwriting existing records."""

    # Ensure the users table exists.
    create_user_table(conn)

    # Import earthquake records only if the table does not exist.
    if not records_table_exists(conn):

        # Check that the dataset is available before importing.
        if not csv_path.exists():
            raise FileNotFoundError(
                f"Earthquake dataset not found: {csv_path}"
            )

        load_csv(conn, csv_path)