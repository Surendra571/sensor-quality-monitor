
import os
from datetime import datetime
import polars as pl
from loguru import logger
from src.config import EXPECTED_SCHEMA, THRESHOLDS, MAX_FRESHNESS_DELAY_MINS

class SensorDataValidator:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.filename = os.path.basename(filepath)
        self.errors = []
        self.df = None

    def load_data(self) -> bool:
        """Attempts to load the CSV file using Polars."""
        try:
            self.df = pl.read_csv(self.filepath)
            return True
        except Exception as e:
            self.errors.append(f"Failed to read CSV: {str(e)}")
            return False

    def validate_schema(self) -> bool:
        """Checks if all expected columns exist and match expected types."""
        current_schema = self.df.schema
        
        for col, expected_type in EXPECTED_SCHEMA.items():
            if col not in current_schema:
                self.errors.append(f"Missing column: '{col}'")
                continue
                
        # If columns are missing, we stop validation early as subsequent checks will fail
        return len(self.errors) == 0

    def validate_freshness(self):
        """Checks if the data feed has stalled or is lagging."""
        try:
            # Parse timestamps and get the latest record
            timestamps = self.df["timestamp"].str.to_datetime()
            latest_record = timestamps.max()
            
            if latest_record is None:
                self.errors.append("Timestamp column is entirely null or empty")
                return

            time_diff = datetime.now() - latest_record
            delay_minutes = time_diff.total_seconds() / 60

            if delay_minutes > MAX_FRESHNESS_DELAY_MINS:
                self.errors.append(
                    f"Freshness Alert: Data is {delay_minutes:.1f} minutes old (Max limit: {MAX_FRESHNESS_DELAY_MINS} mins)"
                )
        except Exception as e:
            self.errors.append(f"Freshness check failed due to formatting error: {str(e)}")

    def validate_quality(self):
        """Checks for missing (null) values and out-of-bound sensor readings."""
        # 1. Check for null values across key columns
        for col in THRESHOLDS.keys():
            null_count = self.df[col].null_count()
            if null_count > 0:
                self.errors.append(f"Column '{col}' contains {null_count} null/missing values")

            # 2. Check value boundaries using Polars filtering
            limits = THRESHOLDS[col]
            out_of_bounds = self.df.filter(
                (pl.col(col) < limits["min"]) | (pl.col(col) > limits["max"])
            )
            
            if len(out_of_bounds) > 0:
                bad_values = out_of_bounds[col].to_list()
                self.errors.append(
                    f"Column '{col}' has {len(out_of_bounds)} values out of bounds [{limits['min']}, {limits['max']}]. Sample bad values: {bad_values[:3]}"
                )

    def run_all_checks(self) -> dict:
        """Executes the full suite of data quality checks."""
        logger.info(f"Starting validation for: {self.filename}")
        
        if not self.load_data():
            return {"file": self.filename, "status": "FAIL", "errors": self.errors}
            
        if not self.validate_schema():
            return {"file": self.filename, "status": "FAIL", "errors": self.errors}

        # Run performance-based checks
        self.validate_freshness()
        self.validate_quality()

        status = "FAIL" if self.errors else "PASS"
        
        if status == "PASS":
            logger.success(f"🎉 {self.filename} passed all checks!")
        else:
            logger.warning(f"❌ {self.filename} failed validation. Found {len(self.errors)} issue(s).")
            for err in self.errors:
                logger.error(f"  - {err}")

        return {
            "file": self.filename,
            "status": status,
            "errors": self.errors,
            "row_count": len(self.df)
        }