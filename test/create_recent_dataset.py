import csv
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys

# Add the backend directory to the Python path
sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor/backend")))

from backend.message_security import generate_hmac

def create_recent_dataset(num_records=20):
    output_path = Path("C:/Users/BIT/OneDrive/Desktop/minor/data/raw/recent_operation.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    records = []
    base_time = datetime.now(timezone.utc) - timedelta(seconds=num_records)

    for i in range(1, num_records + 1):
        record = {
            "device_id": "motor01-node01",
            "seq": i,
            "timestamp": (base_time + timedelta(seconds=i)).isoformat(),
            "temp_c": 30.0 + i * 0.1,
            "current_rms_a": 0.75 + (i % 5) * 0.05,
            "vib_rms_g": 0.05 + (i % 3) * 0.01,
            "sample_window_ms": 1000,
            "firmware_version": "simulator-1.0.0",
            "scenario": "NORMAL",
        }
        record["hmac"] = generate_hmac(record)
        records.append(record)

    fieldnames = list(records[0].keys())
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Created recent dataset with {num_records} records at: {output_path}")

if __name__ == "__main__":
    create_recent_dataset()