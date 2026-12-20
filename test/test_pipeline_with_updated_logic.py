#!/usr/bin/env python3

import csv
from datetime import datetime, timezone
from pathlib import Path
import sys

# Add the backend directory to the Python path
sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor/backend")))

from backend.message_security import generate_hmac
from backend.run_pipeline import main


def make_record(sequence_number: int) -> dict:
    record = {
        "device_id": "motor01-node01",
        "seq": sequence_number,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temp_c": 30.0 + sequence_number * 0.1,
        "current_rms_a": 0.75,
        "vib_rms_g": 0.05,
        "sample_window_ms": 1000,
        "firmware_version": "test-1.0.0",
        "scenario": "TEST",
    }

    record["hmac"] = generate_hmac(record)
    return record


def test_pipeline_with_updated_logic():
    # Create a temporary directory for test files
    test_dir = Path("C:/Users/BIT/OneDrive/Desktop/minor/test/temp")
    test_dir.mkdir(parents=True, exist_ok=True)

    input_file = test_dir / "test_input.csv"
    output_file = test_dir / "pipeline_decisions.csv"

    # Create test records
    records = [
        make_record(1),
        make_record(2),
        make_record(3),
    ]

    # Tamper with the first record
    records[0]["temp_c"] = 15.0

    # Write the records to the input file
    fieldnames = list(records[0].keys())
    with input_file.open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    # Run the pipeline
    main(
        input_file_path=input_file,
        output_file_path=output_file,
    )

    # Read the output file
    with output_file.open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        results = list(csv.DictReader(csv_file))

    # Verify the results
    assert len(results) == 3

    tampered_result = results[0]
    assert tampered_result["validation_status"] == "REJECTED"
    assert tampered_result["classification"] == "CYBER_TELEMETRY_ATTACK_LIKELY"
    assert tampered_result["action"] == "ISOLATE"

    assert tampered_result["predicted_temp_c"] == ""
    assert tampered_result["physical_risk"] == "UNKNOWN"

    assert results[1]["validation_status"] == "TRUSTED"
    assert results[1]["action"] == "ALLOW"

    print("Test passed: Tampered record was rejected and isolated.")

if __name__ == "__main__":
    test_pipeline_with_updated_logic()