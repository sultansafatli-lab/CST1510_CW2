"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.

CW2 improvements:
- Use a shared utility function to handle database
  errors when loading records.
- Store and retrieve user-specific AI conversations
  using the ChatHistory class.
"""

import os
import sqlite3
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database

from app_model.page_utils import load_records_safely
from app_model.session import require_login

from app_model.chat_history import ChatHistory
from app_model.users import get_user

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


def find_api_key():
    """Look in an environment variable first, then in Streamlit secrets."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = None
try:
    conn = connect_database()

    # Load records with consistent database error handling.
    df = load_records_safely(conn)

    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")
        st.stop()

    # Retrieve the authenticated user's database record.
    user = get_user(conn, st.session_state["username"])

    if user is None:
        st.error("User account not found. Please log in again.")
        st.stop()

    # Retrieve the user's unique database ID.
    user_id = user[0]

    # Create a conversation history object for the current user.
    history = ChatHistory(conn, user_id)


    # Retrieve the current user's saved conversation history.
    messages = history.get_messages()

    # Display the saved conversation.
    for message in messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask a question about the data")

    if question:
        with st.chat_message("user"):
            st.write(question)

        with st.spinner("Thinking..."):
            answer = ask_ai(question, df, api_key, messages)

        with st.chat_message("assistant"):
            st.write(answer)

        # Save both the question and answer in a single transaction.
        history.save_exchange(question, answer)

        # Refresh the conversation history after saving.
        messages = history.get_messages()

    # Allow the user to delete their saved conversation history.
    if messages and st.button("Clear chat"):
        history.clear_history()
        st.rerun()

except sqlite3.Error:
    st.error(
        "A database error occurred while processing your conversation. "
        "Please try again."
    )

finally:
    # Close the database connection if it was established.
    if conn is not None:
        conn.close()
