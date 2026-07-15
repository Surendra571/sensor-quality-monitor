# tests/test_detector.py

import os
import pytest
import polars as pl
from src.detector import SensorDataValidator

@pytest.fixture
def sample_good_csv(tmp_path):
    """Fixture to create a temporary valid CSV file."""
    file = tmp_path / "test_good.csv"
    df = pl.DataFrame({
        "timestamp": ["2026-07-15T23:00:00", "2026-07-15T23:05:00"],
        "asset_id": ["PUMP_101", "PUMP_102"],
        "temperature_c": [75.5, 80.0],
        "pressure_bar": [35.0, 42.1],
        "vibration_mm_s": [2.1, 3.4]
    })
    df.write_csv(file)
    return str(file)

@pytest.fixture
def sample_missing_cols_csv(tmp_path):
    """Fixture to create a temporary CSV missing required columns."""
    file = tmp_path / "test_missing.csv"
    df = pl.DataFrame({
        "timestamp": ["2026-07-15T23:00:00"],
        "asset_id": ["PUMP_101"],
        "temperature_c": [75.5]
    })
    df.write_csv(file)
    return str(file)

def test_validator_passes_good_data(sample_good_csv):
    """Ensure a structurally sound and bounded dataset passes validation."""
    validator = SensorDataValidator(sample_good_csv)
    
    # Force mock data loading to run checks safely
    validator.load_data()
    validator.validate_schema()
    validator.validate_quality()
    
    # Good data should accumulate 0 error strings
    assert len(validator.errors) == 0

def test_validator_catches_missing_columns(sample_missing_cols_csv):
    """Ensure the schema validation catches missing fields immediately."""
    validator = SensorDataValidator(sample_missing_cols_csv)
    validator.load_data()
    is_schema_valid = validator.validate_schema()
    
    assert is_schema_valid is False
    assert any("Missing column" in err for err in validator.errors)