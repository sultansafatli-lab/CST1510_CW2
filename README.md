
# Earthquake Data Analysis Dashboard

This project is a Streamlit application that allows users to explore,
visualize, and manage earthquake data. It also provides an AI assistant
that allows users to ask questions about the dataset and gain a better
understanding of the data.

## Data Source

The earthquake data is collected from the United States Geological
Survey (USGS) using its Earthquake API.

Source: [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/query)

## Features

- Register a new account and log in.
- Securely store passwords using bcrypt.
- Search and sort earthquake records.
- Explore the data through interactive charts and filters.
- Add, edit, and delete records from the database.
- Ask questions about the dataset using an AI assistant powered by Groq.
- Maintain conversation history for follow-up questions.
- Perform automated testing using pytest.

## How to Run

### 1. Install the required libraries

```bash
python -m pip install -r requirements.txt
```

### 2. Retrieve the earthquake data from the API

```bash
python fetch_data.py
```

### 3. Load the data into the database

```bash
python load_data.py
```

### 4. Run the Streamlit application

```bash
streamlit run main.py
```

## AI Assistant Setup

To use the AI assistant, a Groq API key is required.

1. Copy `.streamlit/secrets.toml.example` to
   `.streamlit/secrets.toml`.
2. Add your Groq API key to the file.
3. Run the application and open the Ask AI page.

The `secrets.toml` file should not be uploaded to GitHub
because it contains a private API key.

## Project Structure

| File or Folder | Purpose |
|---|---|
| `fetch_data.py` | Collects earthquake data from the API |
| `load_data.py` | Loads the collected data into the SQLite database |
| `main.py` | Starts the Streamlit application |
| `pages/` | Contains the different pages of the application |
| `app_model/` | Contains the database, user authentication, record management, and AI functions |
| `tests/` | Contains the automated tests |
| `DATA/` | Stores the dataset and local database |
| `.streamlit/` | Contains the Streamlit configuration and API key setup |
| `.gitignore` | Prevents sensitive and unnecessary files from being uploaded to GitHub |
| `requirements.txt` | Lists the libraries required to run the project |
| `README.md` | Provides information about the project and how to run it |

## Automated Testing

Automated testing was implemented using pytest to check whether
the main functions of the application work as expected.

To run the tests, use the following command:

```bash
python -m pytest -v
```

A total of 12 automated tests were implemented to test the following:

- User registration and login.
- Password security.
- Adding, updating, and deleting records.
- Searching and validating records.
- Generating data summaries for the AI assistant.
- Receiving responses from the AI assistant.
- Maintaining conversation history.
- Handling a missing API key.

A simulated AI client is used during testing so that the tests
can run without an internet connection or an actual API key.

## Technologies Used

- Python
- Requests
- Pandas
- Matplotlib
- Streamlit
- SQLite
- bcrypt
- OpenAI SDK
- Groq API
- pytest

## Author

**Sultan Safatli**

BSc (Hons) Artificial Intelligence and Data Science

CST1510 - Python for Data Science

Middlesex University Dubai

Academic Year: 2026/2027
