import csv
from datetime import datetime, timezone
from pathlib import Path

from backend.message_security import generate_hmac


DEVICE_ID = "motor01-node01"
SAMPLE_INTERVAL_SECONDS = 1.0
NUMBER_OF_SAMPLES = 40
OVERLOAD_START_SEQUENCE = 8

OUTPUT_FILE = Path("data/raw/compromised_sensor.csv")


def generate_true_state(
    sequence_number: int,
) -> tuple[float, float]:
    elapsed = sequence_number * SAMPLE_INTERVAL_SECONDS

    if sequence_number < OVERLOAD_START_SEQUENCE:
        current = 0.72
        temperature = 30.0 + 0.08 * elapsed
        return current, temperature

    current = 2.4

    overload_elapsed = elapsed - (
        (OVERLOAD_START_SEQUENCE - 1)
        * SAMPLE_INTERVAL_SECONDS
    )

    temperature = 30.5 + 0.45 * overload_elapsed

    return current, temperature


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    records = []

    for sequence_number in range(1, NUMBER_OF_SAMPLES + 1):
        current, true_temperature = generate_true_state(
            sequence_number
        )

        # Deliberately false report, signed using the valid key.
        reported_temperature = 30.0

        record = {
            "device_id": DEVICE_ID,
            "seq": sequence_number,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "temp_c": round(reported_temperature, 3),
            "current_rms_a": round(current, 3),
            "vib_rms_g": 0.05,
            "sample_window_ms": 1000,
            "firmware_version": "simulator-1.0.0",
            "scenario": "COMPROMISED_SENSOR",
        }

        record["hmac"] = generate_hmac(record)
        records.append(record)

    fieldnames = list(records[0].keys())

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(
        f"Saved compromised-sensor dataset to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()