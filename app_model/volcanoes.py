"""
volcanoes.py - Load and prepare volcanic eruption data.

CW2 extension:
Use an independent geological hazards dataset and
object-oriented programming to process volcanic eruptions.
"""

from pathlib import Path
import pandas as pd


RAW_PATH = Path(__file__).resolve().parent.parent / "DATA" / "volcanoes_raw.csv"

CLEAN_PATH = Path(__file__).resolve().parent.parent / "DATA" / "volcanoes.csv"


class VolcanoData:
    """Load, clean and save volcanic eruption data."""

    def __init__(self, path=RAW_PATH):
        """Initialize the dataset path."""
        
        self.path = path
        self.df = None

    def load_data(self):
        """Load the original volcanic eruptions dataset."""
        
        self.df = pd.read_csv(self.path)
        return self.df

    def clean_data(self):
        """Select and rename the required volcanic eruption attributes."""

        if self.df is None:
            raise ValueError("Load the dataset before cleaning it.")

        columns = {
            "HAZ_EVENT_ID": "event_id",
            "YEAR": "year",
            "NAME": "name",
            "COUNTRY": "country",
            "MORPHOLOGY": "volcano_type",
            "ELEVATION": "elevation_m",
            "VEI": "vei",
            "LATITUDE": "latitude",
            "LONGITUDE": "longitude"
        }

        # Select the required columns and rename them.
        self.df = self.df[list(columns)].rename(columns=columns)

        return self.df

    def save_data(self, path=CLEAN_PATH):
        """Save the prepared volcanic eruptions dataset."""

        if self.df is None:
            raise ValueError("Load the dataset before saving it.")

        self.df.to_csv(path, index=False)