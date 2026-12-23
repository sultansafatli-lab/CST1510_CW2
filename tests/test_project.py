
"""
tests/test_project.py - Week 12 (optional):
Automatic checks that need no internet and no API key.

Run from the CST1510_CW2 folder: python -m pytest
"""

import pandas as pd

from app_model.ai import  (
    ask_ai,
    build_data_summary,
    build_combined_summary,
)
from app_model.db import connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user


def make_db(tmp_path):
    """Create a fresh, empty database for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({
        "name": ["a", "b"],
        "score": [1.0, 2.0]
    }).to_sql("records", conn, index=False)
    return conn


# ==========================================
# User authentication tests
# ==========================================

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


# ==========================================
# Database operation tests
# ==========================================

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)

    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3

    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0

    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)

    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ==========================================
# AI functionality tests
# ==========================================

class FakeClient:
    """Simulates the AI client without making real API calls."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(
        pd.DataFrame({"kind": ["cat", "cat", "dog"]})
    )
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()

    answer = ask_ai(
        "How many rows?",
        pd.DataFrame({"x": [1, 2]}),
        client=client
    )

    assert answer == "fake answer"
    assert client.sent[-1] == {
        "role": "user",
        "content": "How many rows?"
    }


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai(
        "hi",
        pd.DataFrame({"x": [1]})
    )


def test_ask_ai_preserves_conversation_history():
    client = FakeClient()

    history = [
        {"role": "user", "content": "How many rows?"},
        {"role": "assistant", "content": "There are 2 rows."}
    ]

    ask_ai(
        "And how many columns?",
        pd.DataFrame({"x": [1, 2]}),
        history=history,
        client=client
    )

    assert client.sent[-3:-1] == history

# ==========================================
# CW2 multi-dataset AI tests
# ==========================================

def test_combined_summary():
    """Verify that both datasets are summarized and labelled."""
    datasets = {
        "Earthquakes": pd.DataFrame({"mag": [3.0, 5.0]}),
        "Volcanoes": pd.DataFrame({"vei": [2, 4, 6]})
    }

    text = build_combined_summary(datasets)

    assert "Dataset: Earthquakes" in text
    assert "Dataset: Volcanoes" in text
    assert "2 rows" in text
    assert "3 rows" in text
    assert "mag" in text
    assert "vei" in text

def test_high_cardinality_summary():
    """Verify that columns with over 20 unique values are summarized."""
    countries = [f"Country_{i}" for i in range(25)]
    countries += ["Japan", "Japan", "Japan"]

    df = pd.DataFrame({"country": countries})

    text = build_data_summary(df)

    assert "Most frequent values in country:" in text
    assert "Japan: 3" in text

def test_identifier_exclusion():
    """Verify that identifiers are excluded from numerical statistics."""
    df = pd.DataFrame({
        "row_id": [1, 2, 3],
        "event_id": [101, 102, 103],
        "mag": [3.0, 4.0, 5.0]
    })

    text = build_data_summary(df)

    # Extract only the numerical statistics section.
    statistics = text.split(
        "Numeric columns (count, mean, min, max):"
    )[1].split("First 5 rows:")[0]

    assert "row_id" not in statistics
    assert "event_id" not in statistics
    assert "mag" in statistics

def test_ask_ai_multiple_datasets():
    """Verify that both dataset summaries are sent to the AI client."""
    client = FakeClient()

    datasets = {
        "Earthquakes": pd.DataFrame({"mag": [3.0, 5.0]}),
        "Volcanoes": pd.DataFrame({"vei": [2, 4, 6]})
    }

    answer = ask_ai(
        "How many records are in each dataset?",
        datasets,
        client=client
    )

    # Verify that the simulated AI response is returned.
    assert answer == "fake answer"

    # Verify that both dataset summaries are sent as context.
    assert client.sent[1]["role"] == "system"
    assert "Dataset: Earthquakes" in client.sent[1]["content"]
    assert "Dataset: Volcanoes" in client.sent[1]["content"]

    # Verify that the user's question is sent correctly.
    assert client.sent[-1] == {
        "role": "user",
        "content": "How many records are in each dataset?"
    }
    
