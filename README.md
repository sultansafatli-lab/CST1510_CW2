# Geological Hazards Data Analysis Dashboard

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-85%20passed-brightgreen)
![Deployment](https://img.shields.io/badge/Deployment-Live-brightgreen)

A Streamlit web application that allows users to explore, visualize,
and manage earthquake and volcanic eruption records, and ask
questions about both datasets using an AI assistant.

The application is designed for students and anyone interested in
exploring geological hazards through interactive data analysis.

Developed for CST1510 - Python for Data Science at
Middlesex University Dubai.

## Live Application

**[Launch the Geological Hazards Dashboard](https://geological-hazards-dashboard.streamlit.app)**

The application is deployed on Streamlit Community Cloud.

## Application Preview

![Geological Hazards Dashboard](assets/screenshots/home.png)

## Table of Contents

- [Features](#features)
- [Data Sources](#data-sources)
- [Installation and Running](#installation-and-running)
- [AI Assistant Setup](#ai-assistant-setup)
- [Project Structure](#project-structure)
- [Automated Testing](#automated-testing)
- [Technologies Used](#technologies-used)
- [Known Limitations](#known-limitations)
- [Acknowledgments](#acknowledgments)
- [Author](#author)

## Features

### User Authentication and Security

- User registration and login.
- Secure password hashing using bcrypt.
- Password validation and duplicate username prevention.
- Session management and protected application pages.

### Earthquake Data Explorer

- Explore 500 earthquake records collected from the USGS API.
- Search, sort and filter earthquake records.
- Analyze data through interactive charts and statistical summaries.
- Explore the correlation between earthquake magnitude and depth.
- Add, edit and delete earthquake records with input validation.

![Earthquake Analysis](assets/screenshots/earthquakes.png)

### Volcanic Eruption Analysis

- Explore 903 historical significant volcanic eruption records.
- Filter records by country, volcano type and year.
- View statistical summaries and interactive charts.
- Explore the geographical distribution of volcanic eruptions
  through an interactive world map.
- Add, edit and delete volcanic eruption records with input validation.
- Preserve unknown Volcanic Explosivity Index (VEI) values.
- Prevent duplicate volcanic eruption event IDs.

![Volcanic Eruption Analysis](assets/screenshots/volcanoes.png)

### AI Assistant

- Ask questions about both geological hazards datasets.
- Receive AI-generated responses based on dataset summaries.
- Maintain conversation history across application pages and
  login sessions.
- Store conversation history separately for each user.
- Clear conversation history when needed.

![Geological Hazards AI Assistant](assets/screenshots/ai_assistant.png)

### Application Reliability

- Automatic database initialization on first launch.
- Preservation of existing records during subsequent launches.
- Input validation and database error handling.
- Modular code with reusable functions and classes.
- 85 automated tests covering core functionality and extensions.
- Online deployment through Streamlit Community Cloud.
- Reusable CRUD operations for both geological hazards datasets.
- Database-level enforcement of unique volcanic eruption event IDs.

## Data Sources

### Earthquake Activity

The earthquake dataset was collected from the United States
Geological Survey (USGS) using its Earthquake API.

- **Provider:** United States Geological Survey (USGS)
- **Original dataset size:** 500 records
- **Minimum magnitude:** 2.5
- **Source:** [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/query)

The dataset contains earthquake locations, timestamps, magnitudes,
depths, magnitude types, significance values and tsunami indicators.

The application uses a collected snapshot of earthquake activity
rather than a continuously updated live feed.

### Significant Volcanic Eruptions

The volcanic eruption dataset was obtained from the NOAA
Significant Volcanic Eruptions Database through the Oak Ridge
National Laboratory (ORNL) Open Energy Data Hub.

- **Provider:** National Oceanic and Atmospheric Administration (NOAA)
- **Original dataset size:** 903 records
- **License:** Public Domain
- **Source:** [Significant Volcanic Eruptions Dataset](https://openenergyhub.ornl.gov/explore/assets/significant-volcanic-eruptions/)

The dataset contains historical volcanic eruption records,
including volcano names, countries, volcano types, eruption years,
elevations, geographical coordinates and Volcanic Explosivity
Index (VEI) values.

The dataset was processed using a custom `VolcanoData` class
to select and rename relevant columns while preserving missing
VEI values.

### Dataset Files

| File | Description |
|---|---|
| `DATA/raw.csv` | Collected and processed earthquake data |
| `DATA/volcanoes_raw.csv` | Original volcanic eruption dataset |
| `DATA/volcanoes.csv` | Cleaned volcanic eruption dataset |

Both datasets are included in the repository to support
reproducibility and automatic database initialization.

## Installation and Running

### Prerequisites

- Python 3.14 (the version used for development and testing)
- Git
- An internet connection for installing dependencies and using
  the AI assistant

### 1. Clone the repository

```bash
git clone https://github.com/sultansafatli-lab/CST1510_CW2.git
cd CST1510_CW2
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install the required libraries

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run main.py
```

The application will open in your web browser at:

http://localhost:8501

### Database Initialization

On the first launch, the application automatically creates the
SQLite database and imports both datasets from the provided CSV
files.

Existing database records are preserved during subsequent
launches.

There is no need to run `fetch_data.py` or `load_data.py` during
the initial setup because the datasets are already included in
the repository.

## AI Assistant Setup

The AI assistant uses the Groq API through the OpenAI SDK
to answer questions about both geological hazards datasets.

### Local Configuration

To enable the AI assistant when running the application locally:

1. Create an account at [Groq Console](https://console.groq.com/).
2. Generate an API key.
3. Copy `.streamlit/secrets.toml.example` to
   `.streamlit/secrets.toml`.
4. Add your API key to the file:

```toml
AI_API_KEY = "your_api_key_here"
```

5. Restart the application and open the Ask AI page.

Alternatively, the API key can be provided through the
`AI_API_KEY` environment variable.

### Cloud Configuration

The deployed application uses Streamlit Community Cloud
secrets to securely access the Groq API.

Users of the deployed application do not need to configure
their own API keys.

### Security and Privacy

- Never upload `.streamlit/secrets.toml` to GitHub.
- The secrets file is excluded from version control using
  `.gitignore`.
- Conversation history is stored separately for each user.
- Questions, conversation history and dataset summaries are
  sent to the AI provider when generating responses.
- Users should avoid including sensitive personal information
  in their questions.

The remaining application features can be used without
an AI API key.

## Project Structure

| File or Folder | Purpose |
|---|---|
| `main.py` | Application entry point, authentication and navigation |
| `fetch_data.py` | Retrieves and processes earthquake data from the USGS API |
| `load_data.py` | Original manual database loading script |
| `auth.py` | Original command-line authentication implementation |
| `pages/` | Streamlit application pages |
| `app_model/db.py` | Database connection management |
| `app_model/schema.py` | Database initialization and data integrity constraints |
| `app_model/users.py` | User authentication and password hashing |
| `app_model/records.py` | Reusable database queries and CRUD operations for both datasets |
| `app_model/session.py` | Session management and access control |
| `app_model/ai.py` | Dataset summaries and AI integration |
| `app_model/chat_history.py` | Persistent user-specific conversation history |
| `app_model/volcanoes.py` | Volcanic eruption data processing |
| `app_model/validation.py` | Earthquake and volcanic eruption record input validation |
| `app_model/page_utils.py` | Reusable page utilities and database error handling |
| `tests/` | Automated tests |
| `DATA/` | Datasets and local database |
| `assets/` | Application photographs and screenshots |
| `.streamlit/` | Application theme and API key configuration |
| `.gitignore` | Excludes sensitive and unnecessary files |
| `requirements.txt` | Required Python libraries |
| `README.md` | Project documentation |

## Automated Testing

The application uses pytest to verify its core functionality,
security, reliability and additional features.

To run the automated tests from the project directory:

```bash
python -m pytest -v
```

### Test Coverage

| Test File | Functionality Tested |
|---|---|
| `test_project.py` | Authentication, CRUD operations, search and AI integration |
| `test_initialisation.py` | Automatic database initialization and data preservation |
| `test_session.py` | Session management and security |
| `test_password_validation.py` | Password validation and bcrypt boundary cases |
| `test_page_utils.py` | Database error handling |
| `test_chat_history.py` | Persistent conversation history and user isolation |
| `test_volcanoes.py` | Volcanic dataset processing and initialization |
| `test_validation.py` | Earthquake and volcanic eruption input validation |
| `test_volcano_crud.py` | Volcanic CRUD operations, event ID uniqueness, missing VEI values and dataset isolation |

### Test Results

- **Total automated tests:** 85
- **Passed:** 85
- **Failed:** 0

Simulated AI clients and in-memory databases are used in tests
to reduce external dependencies and avoid modifying application data.

Manual functional testing was also performed on the local and
deployed applications.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Application development |
| Requests | API data collection |
| Pandas | Data processing and analysis |
| Streamlit | Web interface and visualizations |
| SQLite | Database storage |
| bcrypt | Password hashing |
| OpenAI SDK and Groq API | AI-assisted analysis |
| pytest | Automated testing |
| Streamlit Community Cloud | Application deployment |
| Git and GitHub | Version control |

## Known Limitations

- Earthquake data represents a collected snapshot rather than a live feed.
- The volcanic dataset covers significant historical eruptions only.
- AI responses depend on dataset summaries and may contain inaccuracies.
- AI functionality depends on API availability and usage limits.
- Authenticated users share both geological hazards datasets
  and can modify their records.
- SQLite data on Streamlit Community Cloud may be lost when the
  application is restarted or redeployed.


## Acknowledgments

### Data Providers

- United States Geological Survey (USGS) — earthquake data.
- National Oceanic and Atmospheric Administration (NOAA) —
  significant volcanic eruption data.
- Oak Ridge National Laboratory (ORNL) — volcanic dataset access.

### Image Credits

- [View of the San Andreas Fault](https://www.usgs.gov/media/images/view-san-andreas-fault)
  — U.S. Geological Survey.
- [Kilauea Fissure 8 Eruption](https://commons.wikimedia.org/wiki/File:Kilauea_Fissure_8_cone_erupting_on_6-28-2018.jpg)
  — U.S. Geological Survey, via Wikimedia Commons.

### Generative AI Acknowledgment

OpenAI ChatGPT was used for technical guidance, debugging,
code generation, application improvements, testing assistance
and documentation support.

The incorporated code was reviewed and tested by the author.
Further details of GenAI usage are provided in the accompanying
technical report.

## Author

**Sultan Safatli**

BSc (Hons) Artificial Intelligence and Data Science

CST1510 - Python for Data Science

Middlesex University Dubai

Academic Year: 2026/2027