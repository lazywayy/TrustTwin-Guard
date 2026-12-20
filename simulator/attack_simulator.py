import csv
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys

# Add backend directory to path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from backend.message_security import generate_hmac

def simulate_attack(num_records=10):
    output_path = Path("data/raw/attack_simulation.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    records = []
    base_time = datetime.now(timezone.utc) - timedelta(seconds=num_records)

    for i in range(1, num_records + 1):
        record = {
            "device_id": "motor01-node01",
            "seq": i,
            "timestamp": (base_time + timedelta(seconds=i)).isoformat(),
            "temp_c": 30.0 + i * 0.1,  # Normal temperature
            "current_rms_a": 0.75 + (i % 5) * 0.05,  # Normal current
            "vib_rms_g": 0.05 + (i % 3) * 0.01,  # Normal vibration
            "sample_window_ms": 1000,
            "firmware_version": "simulator-1.0.0",
            "scenario": "NORMAL",
        }

        # Simulate attack by modifying temperature and current
        if i <= 5:  # First 5 records tampered
            record["temp_c"] = 10.0  # Low temperature
            record["current_rms_a"] = 2.0  # High current

        record["hmac"] = generate_hmac(record)  # Generate HMAC
        records.append(record)

    fieldnames = list(records[0].keys())
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Created attack simulation dataset with {num_records} records at: {output_path}")

if __name__ == "__main__":
    simulate_attack()