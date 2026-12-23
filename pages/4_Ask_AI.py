"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.

CW2 improvements:
- Use a shared utility function to handle database
  errors when loading records.
- Store and retrieve user-specific AI conversations
  using the ChatHistory class.
- Integrate earthquake and volcanic eruption datasets
  into a unified geological hazards AI assistant.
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

import pandas as pd
from app_model.schema import VOLCANO_TABLE

st.set_page_config(
    page_title="Geological Hazards AI Assistant", 
    page_icon="✨",
    layout="wide"
)

require_login()

st.title(":violet[Geological Hazards AI Assistant]")

st.write(
    "Explore earthquake activity and significant volcanic "
    "eruptions through AI-assisted data analysis."
)

st.caption(f"AI provider: {AI_PROVIDER}")
st.divider()

def find_api_key():
    """Look in an environment variable first, then in Streamlit secrets."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None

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
    earthquake_df = load_records_safely(conn)
    
    volcano_df = pd.read_sql_query(
        f"SELECT * FROM {VOLCANO_TABLE}", conn
    )

    # Ensure at least one dataset contains records.
    if earthquake_df.empty and volcano_df.empty:
        st.info("Both datasets are empty.")
        st.stop()

    # Organize the datasets by name for AI-assisted analysis.
    datasets = {
        "Earthquake Activity": earthquake_df,
        "Significant Volcanic Eruptions": volcano_df
    }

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

    # Provide example questions to help users explore both datasets.
    with st.expander("Suggested questions"):
        st.markdown("""
        **🌍 Earthquake activity**
        - What is the average earthquake magnitude?
        - What is the deepest recorded earthquake?

        **🌋 Volcanic eruptions**
        - Which country has the most recorded eruptions?
        - What is the highest recorded VEI?

        **✨ Combined analysis**
        - How many records are in each dataset?
        - What information is available in each dataset?
        """
        )
    
    # Display the saved conversation with a custom assistant avatar.
    for message in messages:
        avatar = (
            ":material/auto_awesome:"
            if message["role"] == "assistant"
            else None
        )

        with st.chat_message(message["role"], avatar=avatar):
            st.write(message["content"])

    question = st.chat_input(
        "Ask a question about geological hazards..."
    )

    if question:
        with st.chat_message("user"):
            st.write(question)

        with st.spinner("Thinking..."):
            # Provide both datasets to the AI assistant.
            answer = ask_ai(question, datasets, api_key, messages)

        with st.chat_message("assistant", avatar=":material/auto_awesome:"):
            st.write(answer)

        # Save both the question and answer in a single transaction.
        history.save_exchange(question, answer)

        # Refresh the conversation history after saving.
        messages = history.get_messages()

    # Allow the user to delete their saved conversation history.
    if messages and st.button("Clear chat"):
        history.clear_history()
        st.rerun()

except (sqlite3.Error, pd.errors.DatabaseError):
    st.error(
        "A database error occurred while processing your conversation. "
        "Please try again."
    )

finally:
    # Close the database connection if it was established.
    if conn is not None:
        conn.close()
