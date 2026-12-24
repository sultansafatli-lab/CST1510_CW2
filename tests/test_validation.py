"""
test_validation.py - Test earthquake record validation.

CW2 improvement:
Verify that valid values are accepted and invalid
values are rejected before database operations.
"""

import pytest

from app_model.validation import (
    validate_earthquake_value,
    validate_volcano_value
)

def test_valid_earthquake_values():
    """Valid earthquake attributes should be accepted."""

    values = {
        "time": "2026-12-23 08:00:00",
        "place": "Test location",
        "mag": 4.5,
        "mag_type": "ml",
        "depth_km": 10.0,
        "significance": 150,
        "tsunami": 0
    }

    for column, value in values.items():
        validate_earthquake_value(column, value)

@pytest.mark.parametrize("column, value", [
    ("time", "invalid_date"),
    ("time", "2026-02-30 08:00:00"),
    ("place", ""),
    ("place", "   "),
    ("mag_type", ""),
    ("mag", "invalid"),
    ("mag", float("nan")),
    ("depth_km", float("inf")),
    ("significance", -100),
    ("significance", 100.5),
    ("tsunami", 5)
])

def test_invalid_earthquake_values(column, value):
    """Invalid earthquake attributes should be rejected."""
    with pytest.raises(ValueError):
        validate_earthquake_value(column, value)

def test_negative_measurements():
    """Negative magnitude and depth values should be accepted."""
    validate_earthquake_value("mag", -0.5)
    validate_earthquake_value("depth_km", -1.0)


# ==========================================
# Volcanic eruption validation tests
# ==========================================

def test_valid_volcano_values():
    """Verify that valid volcanic attributes are accepted."""

    values = {
        "event_id": 1000,
        "year": 2026,
        "name": "Test volcano",
        "country": "Japan",
        "volcano_type": "Stratovolcano",
        "elevation_m": 1500,
        "vei": 4,
        "latitude": 35.5,
        "longitude": 138.5
    }

    # Validate each attribute individually.
    for column, value in values.items():
        validate_volcano_value(column, value)


@pytest.mark.parametrize("column, value", [
    ("event_id", 0),
    ("event_id", -1),
    ("event_id", 1.5),
    ("year", 2026.5),
    ("name", ""),
    ("country", "   "),
    ("volcano_type", ""),
    ("elevation_m", float("inf")),
    ("vei", -1),
    ("vei", 9),
    ("vei", 2.5),
    ("latitude", 91),
    ("latitude", -91),
    ("longitude", 181),
    ("longitude", -181)
])
def test_invalid_volcano_values(column, value):
    """Verify that invalid volcanic attributes are rejected."""

    # Each invalid value should raise a validation error.
    with pytest.raises(ValueError):
        validate_volcano_value(column, value)


def test_unknown_vei():
    """Verify that unknown VEI values are accepted."""

    validate_volcano_value("vei", None)


def test_negative_volcano_measurements():
    """Verify that historical years and negative elevations are accepted."""

    validate_volcano_value("year", -500)
    validate_volcano_value("elevation_m", -200)


def test_volcano_boundary_values():
    """Verify that valid geographical and VEI boundaries are accepted."""

    validate_volcano_value("latitude", -90)
    validate_volcano_value("latitude", 90)
    validate_volcano_value("longitude", -180)
    validate_volcano_value("longitude", 180)
    validate_volcano_value("vei", 0)
    validate_volcano_value("vei", 8)
