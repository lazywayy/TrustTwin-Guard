import csv
from datetime import datetime, timezone
from pathlib import Path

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


def test_tampered_record_is_rejected_and_isolated(
    tmp_path: Path,
    monkeypatch,
):
    input_file = tmp_path / "tampered_input.csv"
    output_file = tmp_path / "pipeline_decisions.csv"

    records = [
        make_record(1),
        make_record(2),
        make_record(3),
    ]

    records[0]["temp_c"] = 15.0

    fieldnames = list(records[0].keys())

    with input_file.open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    monkeypatch.setattr(
        "backend.run_pipeline.INPUT_FILE",
        input_file,
    )
    monkeypatch.setattr(
        "backend.run_pipeline.OUTPUT_FILE",
        output_file,
    )

    main()

    with output_file.open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        results = list(csv.DictReader(csv_file))

    assert len(results) == 3

    tampered_result = results[0]

    assert tampered_result["validation_status"] == "REJECTED"
    assert (
        tampered_result["classification"]
        == "CYBER_TELEMETRY_ATTACK_LIKELY"
    )
    assert tampered_result["action"] == "ISOLATE"

    assert tampered_result["predicted_temp_c"] == ""
    assert tampered_result["physical_risk"] == "UNKNOWN"

    assert results[1]["validation_status"] == "TRUSTED"
    assert results[1]["action"] == "ALLOW"