import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys

# Add backend directory to path
sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor")))
from backend.message_security import generate_hmac
from backend.run_pipeline import main


class TestTamperedSensor(unittest.TestCase):
    def test_tampered_sensor_detection(self):
        # Generate fresh tampered data with valid HMACs so the freshness
        # window does not reject the records.
        input_path = Path("data/raw/tampered_sensor.csv")
        input_path.parent.mkdir(parents=True, exist_ok=True)

        records = []
        base_time = datetime.now(timezone.utc) - timedelta(seconds=10)

        for i in range(1, 11):
            record = {
                "device_id": "motor01-node01",
                "seq": i,
                "timestamp": (base_time + timedelta(seconds=i)).isoformat(),
                "temp_c": 100.0,  # Tampered: high temperature
                "current_rms_a": 0.75,
                "vib_rms_g": 0.05,
                "sample_window_ms": 1000,
                "firmware_version": "simulator-1.0.0",
                "scenario": "TAMPERED",
            }
            record["hmac"] = generate_hmac(record)
            records.append(record)

        fieldnames = list(records[0].keys())
        with input_path.open("w", newline="", encoding="utf-8") as csv_file:
            import csv
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

        output_path = Path("data/trusted/tampered_sensor_decisions.csv")

        # Run the pipeline
        main(input_file_path=input_path, output_file_path=output_path)

        # Verify the output
        with output_path.open("r", newline="", encoding="utf-8") as f:
            import csv
            reader = csv.DictReader(f)
            results = list(reader)

        # All tampered records should be flagged as high physical risk
        for row in results:
            self.assertEqual(
                row["physical_risk"],
                "HIGH",
                f"Expected HIGH physical risk for tampered record seq={row['seq']}",
            )

        print("Tampered sensor detection test passed.")


if __name__ == "__main__":
    unittest.main()