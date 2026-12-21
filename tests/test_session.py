"""
CW2 improvement:
Tests for session management and prevention of
session data being shared between users.
"""

import streamlit as st

from app_model.session import init_session, log_in, log_out


def test_session_initialisation(monkeypatch):
    """Check that a new session is unauthenticated."""

    monkeypatch.setattr(st, "session_state", {})

    init_session()

    assert st.session_state["logged_in"] is False
    assert st.session_state["username"] == ""
    assert st.session_state["role"] == ""


def test_login_clears_previous_session(monkeypatch):
    """Check that login removes previous session data."""

    monkeypatch.setattr(st, "session_state", {})

    # Simulate conversation history left by a previous user.
    st.session_state["chat"] = ["Previous conversation"]

    log_in("test_user", "user")

    assert st.session_state["logged_in"] is True
    assert st.session_state["username"] == "test_user"
    assert st.session_state["role"] == "user"
    assert "chat" not in st.session_state


def test_logout_clears_session(monkeypatch):
    """Check that logout removes authentication and conversation history."""

    monkeypatch.setattr(st, "session_state", {})

    log_in("test_user", "user")

    # Simulate an AI conversation.
    st.session_state["chat"] = ["Test conversation"]

    log_out()

    assert st.session_state["logged_in"] is False
    assert st.session_state["username"] == ""
    assert st.session_state["role"] == ""
    assert "chat" not in st.session_state