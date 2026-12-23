"""
main.py - Streamlit application entry point.

CW2 improvements:
- Added automatic database initialization and error handling
  to support fresh installations and cloud deployment.
- Improved the home page presentation and navigation
  for the geological hazards datasets.
"""


import streamlit as st

from app_model.db import connect_database
from app_model.schema import initialise_database
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(
    page_title= "Geological Hazards Dashboard", 
    page_icon= "🏠",
    layout="wide"
    )

init_session()

# Prepare the database before displaying the application.
conn = connect_database()

try:
    initialise_database(conn)
except FileNotFoundError as error:
    st.error(str(error))
    conn.close()
    st.stop()

st.title(":blue[Geological Hazards Data Analysis Dashboard]")

st.caption("Earthquake activity | Volcanic eruptions | AI-assisted analysis")

st.write(
    "Explore geological hazards from around the world through "
    "interactive visualizations, scientific datasets and "
    "AI-assisted data analysis."
)

st.divider()

st.subheader("Explore our datasets")

earthquake_col, volcano_col = st.columns(2)

with earthquake_col:
    with st.container(border=True):
        st.image("assets/earthquake.jpg", width="stretch")
        st.caption(
            "Image source: U.S. Geological Survey (USGS)"
        )

        st.subheader("🌍 :green[Earthquake Activity]")
        st.write(
            "Explore earthquake magnitude, depth, significance "
            "and geographical locations."
        )
        st.caption("Data source: United States Geological Survey (USGS)")

with volcano_col:
    with st.container(border=True):
        st.image("assets/volcano.jpg", width="stretch")
        st.caption(
            "Image source: USGS, via Wikimedia Commons"
        )

        st.subheader("🌋 :orange[Volcanic Eruptions]")
        st.write(
            "Explore historical volcanic eruptions, volcano types, "
            "eruption intensity and geographical distribution."
        )
        st.caption(
            "Data source: NOAA Significant Volcanic Eruptions "
            "Database, accessed via ORNL"
        )


st.divider()

if st.session_state["logged_in"]:
    st.success(
        f"You are logged in as {st.session_state['username']}."
    )

    st.subheader("Explore the application")

    st.write(
        "Select a page below or use the sidebar "
        "to navigate through the application."
    )
    
    # Provide direct navigation to the application pages.
    st.page_link(
        "pages/1_Data.py",
        label="Earthquake Data Explorer",
        icon="🌍"
    )

    st.page_link(
        "pages/2_Dashboard.py",
        label="Earthquake Analysis",
        icon="📊"
    )

    st.page_link(
        "pages/3_Manage.py",
        label="Manage Earthquake Records",
        icon="🛠️"
    )

    st.page_link(
        "pages/4_Ask_AI.py",
        label="Geological Hazards AI Assistant",
        icon="✨"
    )

    st.page_link(
        "pages/5_Volcanoes.py",
        label="Volcanic Eruption Analysis",
        icon="🌋"
    )

    st.divider()
    
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()