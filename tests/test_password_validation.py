"""
CW2 improvement:
Tests for password length validation during
registration and login.
"""

import sqlite3

from app_model.schema import create_user_table
from app_model.users import register_user, login_user, get_user

def test_oversized_password_registration():
    """Check that passwords exceeding 72 bytes are rejected."""

    conn = sqlite3.connect(":memory:")

    try:
        create_user_table(conn)

        ok, message = register_user(conn, "test_user", "A" * 73)

        assert ok is False
        assert message == "Password must not exceed 72 bytes."
        assert get_user(conn, "test_user") is None

    finally:
        conn.close()


def test_oversized_unicode_password():
    """Check that validation uses bytes rather than characters."""

    conn = sqlite3.connect(":memory:")

    try:
        create_user_table(conn)

        password = "👻" * 20

        ok, message = register_user(conn, "test_user", password)

        assert ok is False
        assert message == "Password must not exceed 72 bytes."

    finally:
        conn.close()

def test_maximum_password_length():
    """Check that a password of exactly 72 bytes is accepted."""

    conn = sqlite3.connect(":memory:")

    try:
        create_user_table(conn)

        password = "A" * 72

        ok, message = register_user(conn, "test_user", password)
        assert ok is True

        ok, message = login_user(conn, "test_user", password)
        assert ok is True

    finally:
        conn.close()

def test_oversized_password_login():
    """Check that oversized login passwords are safely rejected."""

    conn = sqlite3.connect(":memory:")

    try:
        create_user_table(conn)

        ok, message = register_user(conn, "test_user", "TestPassword123")
        assert ok is True

        ok, message = login_user(conn, "test_user", "A" * 73)

        assert ok is False
        assert message == "Wrong username or password."

    finally:
        conn.close()
