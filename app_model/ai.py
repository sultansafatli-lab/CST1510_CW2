
"""
ai.py - Week 12: ask an AI model questions about your own data.

Groq (free tier) and OpenAI both use the `openai` library, so the code is the same.
Only the settings below change.

CW2 improvements:
- Support AI-assisted analysis of multiple datasets
  using labelled dataset summaries.
- Enhance dataset summaries by including high-cardinality
  categorical attributes and excluding record identifiers
  from numerical statistics.
"""

from openai import OpenAI, OpenAIError

# ---- Settings ------------------------------------------------------------------
AI_PROVIDER = "groq"

AI_SETTINGS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-20b"
    },
    "openai": {
        "base_url": None,
        "model": "gpt-4o-mini"
    },
}

SYSTEM_PROMPT = (
    "You are a careful geological hazards data assistant. "
    "You are given summaries of one or more datasets, which may "
    "include earthquake activity and significant volcanic eruptions. "
    "Use only the provided dataset summaries to answer questions. "
    "Clearly distinguish between the datasets when answering. "
    "Consider differences in historical coverage and data collection "
    "when comparing them. "
    "Do not infer causal relationships from these summaries. "
    "If the summaries do not contain the answer, say so instead "
    "of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    """Turn a DataFrame into a short piece of text the AI can read.

    We send a SUMMARY, not the whole table: it is cheaper and faster,
    and it keeps the rest of your data private.
    """
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]

    # Exclude record identifiers because they have no analytical value.
    numbers = df.select_dtypes("number").drop(
        columns=["row_id", "event_id"], 
        errors="ignore"
    )
    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())

    # Include high-cardinality categorical columns to support
    # analysis of countries, volcano names and other attributes.
    for column in df.select_dtypes(exclude="number").columns:
        
        # Exclude timestamps from categorical frequency analysis.
        if column == "time":
            continue

        if df[column].nunique() > 1:
            # Limit the summary to the 10 most frequent values
            # to reduce AI token usage.
            counts = df[column].value_counts().head(10)
            
            lines.append(
                f"Most frequent values in {column}: "
                 + ", ".join(f"{k}: {v}" for k, v in counts.items())
            )

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    return "\n".join(lines)

def build_combined_summary(datasets):
    """Build a labelled summary for each dataset."""

    summaries = []

    for name, df in datasets.items():
        summary = build_data_summary(df)
        summaries.append(f"Dataset: {name}\n{summary}")

    return "\n\n".join(summaries)  

def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client: can be passed in for testing, so no real network call is made.

    df: a single DataFrame or a dictionary mapping
    dataset names to DataFrames.
    """
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    # Support both individual and multiple datasets.
    if isinstance(df, dict):
        summary = build_combined_summary(df)
    else:
        summary = build_data_summary(df)
        
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": summary},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"

    return response.choices[0].message.content
