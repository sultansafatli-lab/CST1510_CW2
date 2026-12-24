"""
schema.py - Week 10: create the tables.

CW2 improvements:
- Support automatic database initialization without
  overwriting existing earthquake records.
- Create a chat history table to store user-specific
  AI conversations.
- Support automatic initialization of an independent
  volcanic eruptions dataset.
- Enforce unique event IDs for volcanic eruption records.
"""
from pathlib import Path

from app_model.records import TABLE, load_csv
from app_model.volcanoes import VolcanoData

# Location of the earthquake dataset.
CSV_PATH = Path(__file__).resolve().parent.parent / "DATA" / "raw.csv"

# Name of the volcanic eruptions table.
VOLCANO_TABLE = "volcanoes"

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

def create_chat_history_table(conn):
    """Create the table for storing user conversations."""

    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()

def records_table_exists(conn, table=TABLE):
    """Check whether the specified table exists."""

    cur = conn.cursor()

    # Query SQLite's internal schema to check for the specified table.
    cur.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name = ?",
        (table,)
    )

    # Return True if the table exists, otherwise False.
    return cur.fetchone() is not None

def create_volcano_event_index(conn):
    """Ensure that volcanic eruption event IDs remain unique."""

    cur = conn.cursor()

    # Prevent duplicate event IDs from being inserted or updated.
    cur.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_volcano_event_id
        ON volcanoes (event_id)
    """)

    conn.commit()


def initialise_database(conn, csv_path=CSV_PATH):
    """Initialise the database without overwriting existing records."""

    # Ensure the users table exists.
    create_user_table(conn)

    # Ensure the chat history table exists.
    create_chat_history_table(conn)

    # Import earthquake records only if the table does not exist.
    if not records_table_exists(conn):

        # Check that the dataset is available before importing.
        if not csv_path.exists():
            raise FileNotFoundError(
                f"Earthquake dataset not found: {csv_path}"
            )

        load_csv(conn, csv_path)

    # Import volcanic records only if the table does not exist.
    if not records_table_exists(conn, VOLCANO_TABLE):

        volcanoes = VolcanoData()
        volcanoes.load_data()
        volcanoes.clean_data()

        volcanoes.df.to_sql(
            VOLCANO_TABLE,
            conn,
            if_exists="fail",
            index=False
        )

    # Enforce event ID uniqueness in new and existing databases.
    create_volcano_event_index(conn)
