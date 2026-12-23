"""
validation.py - Validate earthquake record values.

CW2 improvement:
Prevent invalid earthquake data from being added
to or updated in the database.
"""

import math
from datetime import datetime

def validate_earthquake_value(column, value):
    """Validate an individual earthquake attribute."""

    if column == "time":
        try:
            datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            raise ValueError(
                "Time must use the format YYYY-MM-DD HH:MM:SS."
            )

    elif column in ("place", "mag_type"):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{column} must not be empty.")

    elif column in ("mag", "depth_km"):
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{column} must be a finite number.")

    elif column == "significance":
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
            or value % 1 != 0
        ):
            raise ValueError(
                "Significance must be a non-negative integer."
            )

    elif column == "tsunami":
        if value not in (0, 1):
            raise ValueError("Tsunami must be either 0 or 1.")