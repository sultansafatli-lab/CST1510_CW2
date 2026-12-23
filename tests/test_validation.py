"""
test_validation.py - Test earthquake record validation.

CW2 improvement:
Verify that valid values are accepted and invalid
values are rejected before database operations.
"""

import pytest

from app_model.validation import validate_earthquake_value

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