import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure the project root is on sys.path so the script can be run
# directly (e.g. `python backend/telemetry_validator.py`) from any
# working directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.message_security import verify_hmac


INPUT_FILE = Path("data/raw/normal_operation.csv")
TRUSTED_FILE = Path("data/trusted/normal_operation_trusted.csv")
INCIDENT_FILE = Path("data/incidents/normal_operation_incidents.csv")

EXPECTED_DEVICE_ID = "motor01-node01"

MAX_MESSAGE_AGE_SECONDS = 30
MAX_FUTURE_OFFSET_SECONDS = 5

REQUIRED_FIELDS = {
    "device_id",
    "seq",
    "timestamp",
    "temp_c",
    "current_rms_a",
    "vib_rms_g",
    "sample_window_ms",
    "firmware_version",
    "scenario",
    "hmac",
}


def validate_timestamp(timestamp_text: str) -> tuple[bool, str]:
    try:
        message_time = datetime.fromisoformat(timestamp_text)
    except ValueError:
        return False, "Invalid timestamp format"

    if message_time.tzinfo is None:
        return False, "Timestamp must contain timezone information"

    current_time = datetime.now(timezone.utc)
    message_time_utc = message_time.astimezone(timezone.utc)

    age_seconds = (
        current_time - message_time_utc
    ).total_seconds()

    if age_seconds > MAX_MESSAGE_AGE_SECONDS:
        return (
            False,
            f"Message is too old: {age_seconds:.2f} seconds",
        )

    if age_seconds < -MAX_FUTURE_OFFSET_SECONDS:
        return (
            False,
            "Message timestamp is too far in the future: "
            f"{age_seconds:.2f} seconds",
        )

    return True, "Timestamp is fresh"


def validate_record(
    record: dict,
    previous_sequence: int | None,
) -> tuple[str, str]:
    missing_fields = REQUIRED_FIELDS - set(record.keys())

    if missing_fields:
        return (
            "REJECTED",
            f"Missing fields: {sorted(missing_fields)}",
        )

    if record["device_id"] != EXPECTED_DEVICE_ID:
        return "REJECTED", "Unknown device identity"

    if not verify_hmac(record, record["hmac"]):
        return "REJECTED", "Invalid message HMAC"

    try:
        sequence_number = int(record["seq"])
        temperature = float(record["temp_c"])
        current = float(record["current_rms_a"])
        vibration = float(record["vib_rms_g"])
        sample_window = int(record["sample_window_ms"])
    except (TypeError, ValueError):
        return "REJECTED", "Invalid data type"

    if sequence_number <= 0:
        return "REJECTED", "Sequence number must be positive"

    sequence_gap_detected = False

    if previous_sequence is not None:
        if sequence_number <= previous_sequence:
            return (
                "QUARANTINED",
                "Duplicate or replayed sequence number",
            )

        sequence_gap_detected = (
            sequence_number > previous_sequence + 1
        )

    timestamp_valid, timestamp_reason = validate_timestamp(
        record["timestamp"]
    )

    if not timestamp_valid:
        return "QUARANTINED", timestamp_reason

    if not -20.0 <= temperature <= 150.0:
        return "REJECTED", "Temperature outside permitted range"

    if not 0.0 <= current <= 20.0:
        return "REJECTED", "Current outside permitted range"

    if not 0.0 <= vibration <= 20.0:
        return "REJECTED", "Vibration outside permitted range"

    if sample_window <= 0:
        return "REJECTED", "Invalid sample window"

    if sequence_gap_detected:
        return "DEGRADED", "Sequence gap detected"

    return "TRUSTED", "All validation checks passed"


def main() -> None:
    TRUSTED_FILE.parent.mkdir(parents=True, exist_ok=True)
    INCIDENT_FILE.parent.mkdir(parents=True, exist_ok=True)

    output_fields = [
        "device_id",
        "seq",
        "timestamp",
        "temp_c",
        "current_rms_a",
        "vib_rms_g",
        "sample_window_ms",
        "firmware_version",
        "scenario",
        "hmac",
        "validation_status",
        "validation_reason",
    ]

    with (
        INPUT_FILE.open(
            "r", newline="", encoding="utf-8"
        ) as input_file,
        TRUSTED_FILE.open(
            "w", newline="", encoding="utf-8"
        ) as trusted_file,
        INCIDENT_FILE.open(
            "w", newline="", encoding="utf-8"
        ) as incident_file,
    ):
        reader = csv.DictReader(input_file)

        trusted_writer = csv.DictWriter(
            trusted_file,
            fieldnames=output_fields,
        )
        incident_writer = csv.DictWriter(
            incident_file,
            fieldnames=output_fields,
        )

        trusted_writer.writeheader()
        incident_writer.writeheader()

        previous_sequence = None

        for record in reader:
            status, reason = validate_record(
                record,
                previous_sequence,
            )

            record["validation_status"] = status
            record["validation_reason"] = reason

            if status in {"TRUSTED", "DEGRADED"}:
                trusted_writer.writerow(record)
            else:
                incident_writer.writerow(record)

            if status != "TRUSTED":
                print(
                    f"seq={record.get('seq')} | "
                    f"{status} | {reason}"
                )

            if status in {"TRUSTED", "DEGRADED"}:
                previous_sequence = int(record["seq"])

    print(f"Trusted telemetry saved to: {TRUSTED_FILE}")
    print(f"Incidents saved to: {INCIDENT_FILE}")


if __name__ == "__main__":
    main()