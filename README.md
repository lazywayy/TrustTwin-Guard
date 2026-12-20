# TrustTwin-Guard

A cyber-physical decision system that verifies telemetry integrity and
physical-model consistency before making motor maintenance or safety
decisions.

## Project Structure

```
trusttwin-guard/
├── backend/
│   ├── __init__.py
│   ├── message_security.py          # HMAC generation/verification
│   ├── telemetry_validator.py       # Schema, identity, freshness, sequence checks
│   ├── twin_engine.py               # Thermal digital twin
│   ├── decision_engine.py           # Fault/attack attribution
│   ├── command_guard.py             # Command authorization
│   ├── recovery_manager.py          # State machine for safe recovery
│   ├── mqtt_ingestor.py             # Live MQTT ingestion
│   └── run_pipeline.py              # Main offline pipeline runner
├── simulator/
│   ├── motor_simulator.py
│   ├── signed_motor_simulator.py
│   ├── overload_motor_simulator.py
│   ├── compromised_sensor_simulator.py
│   ├── attack_simulator.py
│   ├── tampered_sensor_simulator.py
│   ├── create_replay_attack.py
│   └── create_tampered_attack.py
├── dashboard/
│   ├── dashboard.py
│   └── dashboard_with_tampered_data.py
├── test/
│   ├── test_decision_engine.py
│   ├── test_telemetry_validator.py
│   ├── test_twin_engine.py
│   ├── test_message_security.py
│   ├── test_pipeline.py
│   ├── test_pipeline_sequence_tracking.py
│   ├── test_compromised_sensor_pipeline.py
│   ├── test_tampered_sensor.py
│   ├── test_attack_simulation.py
│   ├── test_pipeline_with_updated_logic.py
│   └── manual_decision_engine_test.py
├── data/
│   ├── raw/                        # Input telemetry CSVs
│   ├── trusted/                    # Validated telemetry
│   └── incidents/                  # Rejected/quarantined events
└── requirements.txt
```

## Setup

### 1. Create and activate a virtual environment

```bash
cd /path/to/trusttwin-guard
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS/Linux
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Install pytest (for running tests)

```bash
pip install pytest
```

## How to Run

### A. Generate a valid dataset (with correct HMACs)

```bash
python test/create_valid_hmac_dataset.py
```

This creates `data/raw/valid_hmac_operation.csv` with 20 records and valid
HMACs.

### B. Run the main pipeline

```bash
cd /path/to/trusttwin-guard
python backend/run_pipeline.py --input data/raw/valid_hmac_operation.csv --output data/trusted/pipeline_decisions.csv
```

Output is written to `data/trusted/pipeline_decisions.csv`.

### C. Run the Streamlit dashboard

```bash
streamlit run dashboard/dashboard.py
```

This opens a browser tab showing:
- Temperature, current, and vibration over time
- Telemetry trust score distribution
- Physical risk distribution
- Decision logs

### D. Simulate tampered sensor data and run the pipeline

```bash
python simulator/tampered_sensor_simulator.py
python backend/run_pipeline.py --input data/raw/tampered_sensor.csv --output data/trusted/tampered_sensor_decisions.csv
```

### E. Simulate a cyber attack and run the pipeline

```bash
python simulator/attack_simulator.py
python backend/run_pipeline.py --input data/raw/attack_simulation.csv --output data/trusted/attack_simulation_decisions.csv
```

### F. Run the MQTT ingestor (live telemetry)

First start a local Mosquitto broker:

```bash
sudo systemctl start mosquitto
```

Then run the ingestor:

```bash
python backend/mqtt_ingestor.py
```

### G. Run the tests

```bash
pytest test/
```

## Configuration

All thresholds are hardcoded in the backend modules. To tune them,
edit the constants in:

- `backend/telemetry_validator.py`:
  - `MAX_MESSAGE_AGE_SECONDS = 3600`
  - `MAX_FUTURE_OFFSET_SECONDS = 5`
- `backend/twin_engine.py`:
  - `heating_coefficient`, `cooling_coefficient`
- `backend/recovery_manager.py`:
  - `required_clean_window`, `max_residual_threshold`, `min_trust_threshold`
- `backend/command_guard.py`:
  - `max_message_age_ms`, `ALLOWLIST_ACTIONS`, `AUTHORIZED_ISSUERS`

## Notes

- The HMAC secret in `backend/message_security.py` is a development
  secret. Replace it before any real deployment.
- The `MAX_MESSAGE_AGE_SECONDS` value of 3600 is set to allow
  offline CSV testing. Lower it to 30 for live MQTT operation.
- The ESP8266 firmware is not included; the simulator generates
  equivalent signed telemetry for testing the backend.