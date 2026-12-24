"""
validation.py - Validate geological hazard record values.

CW2 improvements:
- Prevent invalid earthquake records from being added
  to or updated in the database.
- Validate volcanic eruption attributes.
- Preserve unknown VEI values and historical measurements.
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


# ==========================================
# Volcanic eruption record validation
# ==========================================

def validate_volcano_value(column, value):
    """Validate an individual volcanic eruption attribute."""

    # Ensure that event IDs are positive integers.
    if column == "event_id":
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value <= 0
            or value % 1 != 0
        ):
            raise ValueError(
                "Event ID must be a positive integer."
            )

    # Allow negative years to represent historical BCE eruptions.
    elif column == "year":
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value % 1 != 0
        ):
            raise ValueError("Year must be an integer.")

    # Prevent empty descriptive attributes.
    elif column in ("name", "country", "volcano_type"):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{column} must not be empty.")

    # Allow negative elevations for volcanoes below sea level.
    elif column == "elevation_m":
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError("Elevation must be a finite number.")

    # Preserve unknown VEI values instead of replacing them with zero.
    elif column == "vei":
        if value is None:
            return

        # The Volcanic Explosivity Index ranges from 0 to 8.
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not 0 <= value <= 8
            or value % 1 != 0
        ):
            raise ValueError(
                "VEI must be an integer between 0 and 8 or unknown."
            )

    # Validate geographical latitude.
    elif column == "latitude":
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not -90 <= value <= 90
        ):
            raise ValueError(
                "Latitude must be between -90 and 90."
            )

    # Validate geographical longitude.
    elif column == "longitude":
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not -180 <= value <= 180
        ):
            raise ValueError(
                "Longitude must be between -180 and 180."
            )
