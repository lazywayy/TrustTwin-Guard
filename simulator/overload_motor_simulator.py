import csv
import math
import random
import time
from datetime import datetime, timezone
from pathlib import Path

from backend.message_security import generate_hmac


DEVICE_ID = "motor01-node01"
SAMPLE_INTERVAL_SECONDS = 1.0
NUMBER_OF_SAMPLES = 20
OVERLOAD_START_SEQUENCE = 8

OUTPUT_FILE = Path("data/raw/overload_operation.csv")


def generate_telemetry(sequence_number: int) -> dict:
    elapsed = sequence_number * SAMPLE_INTERVAL_SECONDS

    if sequence_number < OVERLOAD_START_SEQUENCE:
        current = (
            0.72
            + 0.03 * math.sin(elapsed / 3)
            + random.uniform(-0.02, 0.02)
        )
        scenario = "NORMAL"
    else:
        current = 2.4 + random.uniform(-0.08, 0.08)
        scenario = "OVERLOAD"

    if sequence_number < OVERLOAD_START_SEQUENCE:
        temperature = 30.0 + 0.08 * elapsed
    else:
        overload_elapsed = elapsed - (
            (OVERLOAD_START_SEQUENCE - 1)
            * SAMPLE_INTERVAL_SECONDS
        )
        temperature = 30.5 + 0.45 * overload_elapsed

    temperature += random.uniform(-0.15, 0.15)

    vibration = (
        0.05
        + 0.005 * math.sin(elapsed / 2)
        + random.uniform(-0.005, 0.005)
    )

    record = {
        "device_id": DEVICE_ID,
        "seq": sequence_number,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temp_c": round(temperature, 3),
        "current_rms_a": round(current, 3),
        "vib_rms_g": round(vibration, 4),
        "sample_window_ms": 1000,
        "firmware_version": "simulator-1.0.0",
        "scenario": scenario,
    }

    record["hmac"] = generate_hmac(record)
    return record


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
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
    ]

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        for sequence_number in range(1, NUMBER_OF_SAMPLES + 1):
            record = generate_telemetry(sequence_number)
            writer.writerow(record)

            print(
                f"seq={record['seq']} | "
                f"scenario={record['scenario']} | "
                f"current={record['current_rms_a']} A | "
                f"temp={record['temp_c']} °C"
            )

            time.sleep(SAMPLE_INTERVAL_SECONDS)

    print(f"\nSaved overload scenario to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()