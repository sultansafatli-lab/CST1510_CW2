"""
records.py - Database record operations.

CW2 improvements:
- Support earthquake and volcanic eruption records.
- Validate table and column names before constructing SQL queries.
- Preserve compatibility with existing earthquake operations.
"""

import pandas as pd

TABLE = "records"
ALLOWED_TABLES = ("records", "volcanoes")


def _check_table(table):
    """Ensure that only supported dataset tables can be accessed."""
    if table not in ALLOWED_TABLES:
        raise ValueError(f"Unknown table: {table}")


def load_csv(conn, csv_path):
    """Copy a CSV file into the earthquake records table."""
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


def get_columns(conn, table=TABLE):
    """Return the column names of the selected table."""
    _check_table(table)

    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table} LIMIT 0")
    return [column[0] for column in cur.description]


def get_all_records(conn, table=TABLE):
    """Return all records with their SQLite row IDs."""
    _check_table(table)

    return pd.read_sql(
        f"SELECT rowid AS row_id, * FROM {table}",
        conn
    )


def count_records(conn, table=TABLE):
    """Return the number of records in the selected table."""
    _check_table(table)

    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    return cur.fetchone()[0]


def _check_column(conn, column, table=TABLE):
    """Validate a column name against the selected table."""
    if column not in get_columns(conn, table):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text, table=TABLE):
    """Return records containing the specified search text."""
    _check_column(conn, column, table)

    sql = (
        f"SELECT rowid AS row_id, * FROM {table} "
        f"WHERE {column} LIKE ?"
    )

    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, values, table=TABLE):
    """Insert a record into the selected table."""
    _check_table(table)

    for column in values:
        _check_column(conn, column, table)

    names = ", ".join(values)
    marks = ", ".join("?" for _ in values)

    cur = conn.cursor()
    cur.execute(
        f"INSERT INTO {table} ({names}) VALUES ({marks})",
        tuple(values.values())
    )
    conn.commit()


def update_record(conn, row_id, column, value, table=TABLE):
    """Update one attribute of a record in the selected table."""
    _check_column(conn, column, table)

    cur = conn.cursor()
    cur.execute(
        f"UPDATE {table} SET {column} = ? WHERE rowid = ?",
        (value, row_id)
    )
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id, table=TABLE):
    """Delete a record from the selected table."""
    _check_table(table)

    cur = conn.cursor()
    cur.execute(
        f"DELETE FROM {table} WHERE rowid = ?",
        (row_id,)
    )
    conn.commit()
    return cur.rowcount
