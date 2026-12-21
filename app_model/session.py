"""
session.py - Manage user authentication and session state.

CW2 improvement:
Clear previous session data during login and logout
to prevent information from being shared between users.
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    """Start a new authenticated user session"""

    # Remove any data left by a previous user.
    st.session_state.clear()

    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Clear user session data and reset authentication."""

    # remove all session data, including AI conversation history.
    st.session_state.clear()

    # Restore the default unauthenticated session.
    init_session()


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")