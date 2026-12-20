import csv
from datetime import datetime, timezone

from backend import run_pipeline
from backend.message_security import generate_hmac


def make_signed_record(sequence_number: int) -> dict:
    record = {
        "device_id": "motor01-node01",
        "seq": sequence_number,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temp_c": 30.0,
        "current_rms_a": 0.75,
        "vib_rms_g": 0.05,
        "sample_window_ms": 1000,
        "firmware_version": "test-1.0.0",
        "scenario": "SEQUENCE_TEST",
    }

    record["hmac"] = generate_hmac(record)
    return record


def run_records(records, tmp_path):
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "decisions.csv"

    with input_path.open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=list(records[0].keys()),
        )
        writer.writeheader()
        writer.writerows(records)

    run_pipeline.main(
        input_file_path=input_path,
        output_file_path=output_path,
    )

    with output_path.open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        return list(csv.DictReader(csv_file))


def test_sequence_tracking_resumes_after_valid_gap(tmp_path):
    records = [
        make_signed_record(1),
        make_signed_record(2),
        make_signed_record(4),
        make_signed_record(5),
    ]

    results = run_records(records, tmp_path)

    assert [
        row["validation_status"]
        for row in results
    ] == [
        "TRUSTED",
        "TRUSTED",
        "DEGRADED",
        "TRUSTED",
    ]

    assert results[2]["action"] == "HOLD"
    assert results[2]["predicted_temp_c"] == ""

    assert results[3]["predicted_temp_c"] != ""
    assert results[3]["action"] == "ALLOW"


def test_rejected_high_sequence_does_not_advance_tracker(tmp_path):
    tampered_record = make_signed_record(999)
    tampered_record["temp_c"] = 10.0

    records = [
        make_signed_record(1),
        make_signed_record(2),
        tampered_record,
        make_signed_record(3),
    ]

    results = run_records(records, tmp_path)

    assert [
        row["validation_status"]
        for row in results
    ] == [
        "TRUSTED",
        "TRUSTED",
        "REJECTED",
        "TRUSTED",
    ]

    assert (
        results[2]["validation_reason"]
        == "Invalid message HMAC"
    )
    assert results[2]["predicted_temp_c"] == ""
    assert results[3]["action"] == "ALLOW"


def test_replay_does_not_move_tracker_backward(tmp_path):
    records = [
        make_signed_record(1),
        make_signed_record(2),
        make_signed_record(1),
        make_signed_record(3),
    ]

    results = run_records(records, tmp_path)

    assert [
        row["validation_status"]
        for row in results
    ] == [
        "TRUSTED",
        "TRUSTED",
        "QUARANTINED",
        "TRUSTED",
    ]

    assert results[2]["validation_reason"] == (
        "Duplicate or replayed sequence number"
    )
    assert results[3]["action"] == "ALLOW"