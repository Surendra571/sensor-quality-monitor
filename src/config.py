
# Expected schema (column names and their Polars data types)
EXPECTED_SCHEMA = {
    "timestamp": "String",  # We will parse this to Datetime in the detector
    "asset_id": "String",
    "temperature_c": "Float64",
    "pressure_bar": "Float64",
    "vibration_mm_s": "Float64"
}

# Physical threshold limits for industrial sensors
THRESHOLDS = {
    "temperature_c": {"min": -40.0, "max": 120.0},     # Temperatures outside this range are highly anomalous
    "pressure_bar": {"min": 0.0, "max": 100.0},        # Pressure can't be negative
    "vibration_mm_s": {"min": 0.0, "max": 15.0}        # Extreme vibration indicates imminent failure
}

# Max allowed age of the latest record (in minutes) before we flag a "Stale Data" alert
MAX_FRESHNESS_DELAY_MINS = 15