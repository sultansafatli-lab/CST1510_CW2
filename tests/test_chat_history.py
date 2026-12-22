"""
test_chat_history.py - Automated tests for persistent AI conversations.

CW2 extension:
Verify message storage, retrieval, user isolation,
transaction rollback and conversation deletion.
"""

import sqlite3
import pytest

from app_model.chat_history import ChatHistory
from app_model.schema import create_user_table, create_chat_history_table

@pytest.fixture
def connection():
    """Prepare a temporary database for conversation history tests."""

    conn = sqlite3.connect(":memory:")

    # Enable foreign-key constraints.
    conn.execute("PRAGMA foreign_keys = ON")

    create_user_table(conn)
    create_chat_history_table(conn)

    # Create two test users.
    conn.executemany(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        [
            ("user1", "dummy_hash"),
            ("user2", "dummy_hash")
        ]
    )

    conn.commit()

    try:
        yield conn
    finally:
        conn.close()

def test_add_messages(connection):
    """Verify that an individual message is stored correctly."""

    history = ChatHistory(connection, 1)

    history.add_message("user", "Hello!")

    assert history.get_messages() == [
        {"role": "user", "content": "Hello!"}
    ]

def test_save_exchange(connection):
    """Verify that a question and answer are saved in order."""

    history = ChatHistory(connection, 1)

    history.save_exchange("Hello!", "How can I help you?")

    assert history.get_messages() == [
      {"role": "user", "content": "Hello!"},
      {"role": "assistant", "content": "How can I help you?"}  
    ]

def test_empty_history(connection):
    """Verify that a new user has no conversation history."""

    history = ChatHistory(connection, 1)

    assert history.get_messages() == []

def test_user_history_isolation(connection):
    """Verify that users cannot retrieve each other's messages."""

    history1 = ChatHistory(connection, 1)
    history2 = ChatHistory(connection, 2)

    history1.add_message("user", "Message from user 1")
    history2.add_message("user", "Message from user 2")

    assert history1.get_messages() == [
        {"role": "user", "content": "Message from user 1"}
    ]

    assert history2.get_messages() == [
        {"role": "user", "content": "Message from user 2"}
    ]

def test_clear_history(connection):
    """Verify that clearing history affects only the current user."""

    history1 = ChatHistory(connection, 1)
    history2 = ChatHistory(connection, 2)

    history1.add_message("user", "Message from user 1")
    history2.add_message("user", "Message from user 2")

    history1.clear_history()

    assert history1.get_messages() == []

    assert history2.get_messages() == [
        {"role": "user", "content": "Message from user 2"}
    ]

def test_invalid_role(connection):
    """Verify that unsupported message roles are rejected."""

    history = ChatHistory(connection, 1)

    with pytest.raises(ValueError, match="Invalid message role."):
        history.add_message("invalid", "Test message")

    assert history.get_messages() == []

def test_exchange_rollback(connection):
    """Verify that a failed exchange is rolled back completely."""

    history = ChatHistory(connection, 1)

    history.add_message("user", "Existing message")

    with pytest.raises(sqlite3.IntegrityError):
        history.save_exchange("New question", None)

    assert history.get_messages() == [
        {"role": "user", "content": "Existing message"}
    ]

def test_user_deletion_cascade(connection):
    """Verify that deleting a user also deletes their messages."""

    history1 = ChatHistory(connection, 1)
    history2 = ChatHistory(connection, 2)

    history1.add_message("user", "Message from user 1")
    history2.add_message("user", "Message from user 2")

    connection.execute(
        "DELETE FROM users WHERE id = ?",
        (1,)
    )
    connection.commit()

    assert history1.get_messages() == []

    assert history2.get_messages() == [
        {"role": "user", "content": "Message from user 2"}
    ]