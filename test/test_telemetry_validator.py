from datetime import datetime, timedelta, timezone

import pytest

from backend.message_security import generate_hmac
from backend.telemetry_validator import validate_record


def make_signed_record(**overrides) -> dict:
    record = {
        "device_id": "motor01-node01",
        "seq": 7,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temp_c": 30.0,
        "current_rms_a": 0.75,
        "vib_rms_g": 0.05,
        "sample_window_ms": 1000,
        "firmware_version": "test-1.0.0",
        "scenario": "VALIDATION_TEST",
    }

    record.update(overrides)
    record["hmac"] = generate_hmac(record)

    return record


def test_valid_sequence_gap_is_degraded():
    record = make_signed_record()

    status, reason = validate_record(
        record,
        previous_sequence=5,
    )

    assert status == "DEGRADED"
    assert reason == "Sequence gap detected"


def test_sequence_gap_does_not_bypass_freshness():
    old_timestamp = (
        datetime.now(timezone.utc) - timedelta(minutes=5)
    ).isoformat()

    record = make_signed_record(timestamp=old_timestamp)

    status, reason = validate_record(
        record,
        previous_sequence=5,
    )

    assert status == "QUARANTINED"
    assert "Message is too old" in reason


@pytest.mark.parametrize(
    ("field", "value", "expected_reason"),
    [
        (
            "temp_c",
            200.0,
            "Temperature outside permitted range",
        ),
        (
            "current_rms_a",
            25.0,
            "Current outside permitted range",
        ),
        (
            "vib_rms_g",
            25.0,
            "Vibration outside permitted range",
        ),
        (
            "sample_window_ms",
            0,
            "Invalid sample window",
        ),
    ],
)
def test_sequence_gap_does_not_bypass_value_checks(
    field,
    value,
    expected_reason,
):
    record = make_signed_record(**{field: value})

    status, reason = validate_record(
        record,
        previous_sequence=5,
    )

    assert status == "REJECTED"
    assert reason == expected_reason