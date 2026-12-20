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

OUTPUT_FILE = Path("data/raw/normal_operation.csv")


def generate_telemetry(sequence_number: int) -> dict:
    elapsed = sequence_number * SAMPLE_INTERVAL_SECONDS

    temperature = (
        30.0
        + 0.08 * elapsed
        + random.uniform(-0.15, 0.15)
    )

    current = (
        0.72
        + 0.03 * math.sin(elapsed / 3)
        + random.uniform(-0.02, 0.02)
    )

    vibration = (
        0.05
        + 0.005 * math.sin(elapsed / 2)
        + random.uniform(-0.005, 0.005)
    )

    telemetry = {
        "device_id": DEVICE_ID,
        "seq": sequence_number,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temp_c": round(temperature, 3),
        "current_rms_a": round(current, 3),
        "vib_rms_g": round(vibration, 4),
        "sample_window_ms": 1000,
        "firmware_version": "simulator-1.0.0",
        "scenario": "NORMAL",
    }

    telemetry["hmac"] = generate_hmac(telemetry)
    return telemetry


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
            telemetry = generate_telemetry(sequence_number)
            writer.writerow(telemetry)

            print(
                f"seq={telemetry['seq']} | "
                f"temp={telemetry['temp_c']} °C | "
                f"current={telemetry['current_rms_a']} A | "
                f"vibration={telemetry['vib_rms_g']} g"
            )

            time.sleep(SAMPLE_INTERVAL_SECONDS)

    print(f"\nSaved signed telemetry to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()