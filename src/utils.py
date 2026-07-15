import os
import random
from datetime import datetime, timedelta
import polars as pl

def generate_mock_sensor_data(output_dir: str, data_type: str = "good"):
    """
    Generates simulated industrial sensor data.
    data_type options: 'good', 'stale', 'corrupt', 'missing_columns'
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Handle Timestamp generation based on data health
    base_time = datetime.now()
    if data_type == "stale":
        # Simulate data delayed by 4 hours
        base_time = datetime.now() - timedelta(hours=4)
        
    timestamps = [base_time - timedelta(minutes=i*5) for i in range(20)]
    
    # 2. Build standard data lists
    pump_ids = [f"PUMP_{random.randint(101, 103)}" for _ in range(20)]
    
    if data_type == "corrupt":
        # Introduce physically impossible temperatures
        temperatures = [random.choice([-999.0, 1500.0, None]) for _ in range(20)]
        pressures = [random.uniform(10.0, 50.0) for _ in range(20)]
    else:
        temperatures = [random.uniform(65.0, 95.0) for _ in range(20)]
        pressures = [random.uniform(30.0, 45.0) for _ in range(20)]
        
    vibrations = [random.uniform(1.2, 4.5) for _ in range(20)]

    # 3. Create Polars DataFrame based on type
    if data_type == "missing_columns":
        # Drop the vibration column entirely to test schema enforcement
        data = {
            "timestamp": [t.isoformat() for t in timestamps],
            "asset_id": pump_ids,
            "temperature_c": temperatures,
        }
    else:
        data = {
            "timestamp": [t.isoformat() for t in timestamps],
            "asset_id": pump_ids,
            "temperature_c": temperatures,
            "pressure_bar": pressures,
            "vibration_mm_s": vibrations
        }
        
    df = pl.DataFrame(data)
    
    # Save file to the incoming folder
    filename = f"sensor_feed_{data_type}_{int(datetime.now().timestamp())}.csv"
    filepath = os.path.join(output_dir, filename)
    df.write_csv(filepath)
    print(f"Generated {data_type} dataset at: {filepath}")

# This block must be perfectly aligned to the left margin, and everything inside it must be indented by 4 spaces.
if __name__ == "__main__":
    incoming_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/incoming"))
    
    generate_mock_sensor_data(incoming_path, "good")
    generate_mock_sensor_data(incoming_path, "stale")
    generate_mock_sensor_data(incoming_path, "corrupt")
    generate_mock_sensor_data(incoming_path, "missing_columns")