
# Industrial IoT Sensor Data Quality & Freshness Monitor

A production-grade, highly optimized data validation pipeline built to enforce structural, quality, and time-series freshness constraints on industrial machinery telemetry (Pumps, Compressors, and Turbines). 

This project simulates the enterprise data ingestion guards used in predictive maintenance architectures to isolate corrupt metrics before they reach downstream Machine Learning feature stores or analytical data lakehouses.

---

## 🛠️ Architecture & Features

- **High-Performance Data Processing:** Implemented using **Polars** to leverage multi-threaded, memory-efficient data frame operations over traditional Pandas.
- **Automated Data Routing:** Valid datasets are automatically moved to an `/archive` layer for downstream utilization, while corrupted or lagging files are quarantined in place for engineering intervention.
- **Comprehensive Validation Checks:**
  - **Schema Enforcement:** Validates column existence and core structural alignment.
  - **Freshness Auditing:** Tracks time-series delay relative to wall-clock time to flag pipeline stalls.
  - **Quality Bounds:** Uses vectorised filtering to pinpoint missing (null) values and physically impossible sensor readouts (e.g., extreme temperature/vibration anomalies).
- **Production Testing:** Packaged with automated unit tests using `pytest` to guarantee component reliability.

---

## 📂 Project Structure

```text
sensor-quality-monitor/
│
├── data/
│   ├── incoming/          # Landing zone for raw operational sensor feeds
│   └── archive/           # Target destination for verified, clean datasets
│
├── src/
│   ├── __init__.py
│   ├── config.py          # Operational thresholds, expected schemas, and SLA window targets
│   ├── detector.py        # Core validator engine built with Polars
│   └── utils.py           # Mock IoT telemetry data engine (generates edge-case errors)
│
├── tests/
│   ├── __init__.py
│   └── test_detector.py   # Automated unit tests for pipeline logic
│
├── main.py                # Pipeline entrypoint and orchestration logic
├── requirements.txt       # Project dependencies
└── README.md              # Technical documentation

```

---

## 🚦 Getting Started

### 1. Environment Setup

Clone this repository and install the required processing and logging tools:

```bash
pip install -r requirements.txt

```

### 2. Generate Simulated IoT Data Streams

Execute the data utility script to populate your incoming directory with a realistic mix of healthy, corrupted, stale, and structurally malformed CSV sensor data:

```bash
python src/utils.py

```

### 3. Run the Monitoring Pipeline

Execute the master orchestrator to run the detection suite across all incoming data streams:

```bash
python main.py

```

### 4. Run Automated Unit Tests

Verify pipeline processing logic against programmatic test fixtures:

```bash
python -m pytest

```

---

## 📋 Configuration Rules & Thresholds

Pipeline operational boundaries are decoupled into `src/config.py` for easy adjustment as industrial equipment tolerances change:

| Metric Name | Minimum Threshold | Maximum Threshold | Target Condition |
| --- | --- | --- | --- |
| `temperature_c` | -40.0°C | 120.0°C | Physical boundaries of asset operation |
| `pressure_bar` | 0.0 bar | 100.0 bar | Prevent negative value telemetry errors |
| `vibration_mm_s` | 0.0 mm/s | 15.0 mm/s | Structural mechanical fatigue limits |
| **Pipeline SLA** | *N/A* | *15 Minutes* | Maximum allowed latency for incoming files |

```

---
