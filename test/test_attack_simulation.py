import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys
import csv

# Add backend directory to path
sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor")))
from backend.message_security import generate_hmac
from backend.run_pipeline import main


class TestAttackSimulation(unittest.TestCase):
    def test_attack_classification(self):
        # Generate fresh attack data with valid HMACs so the freshness
        # window does not reject the records.
        input_path = Path("data/raw/attack_simulation.csv")
        input_path.parent.mkdir(parents=True, exist_ok=True)

        records = []
        base_time = datetime.now(timezone.utc) - timedelta(seconds=10)

        for i in range(1, 11):
            record = {
                "device_id": "motor01-node01",
                "seq": i,
                "timestamp": (base_time + timedelta(seconds=i)).isoformat(),
                "temp_c": 10.0,  # Tampered: low temperature
                "current_rms_a": 2.0,  # Tampered: high current
                "vib_rms_g": 0.05,
                "sample_window_ms": 1000,
                "firmware_version": "simulator-1.0.0",
                "scenario": "ATTACK",
            }
            record["hmac"] = generate_hmac(record)
            records.append(record)

        fieldnames = list(records[0].keys())
        with input_path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

        output_path = Path("data/trusted/attack_simulation_decisions.csv")

        # Run the pipeline
        main(input_file_path=input_path, output_file_path=output_path)

        # Verify the output
        with output_path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            results = list(reader)

        # All attack records should be classified as MIXED_ATTACK_AND_FAULT
        # because high physical risk + temperature below twin prediction
        for row in results:
            self.assertEqual(
                row["classification"],
                "MIXED_ATTACK_AND_FAULT",
                f"Expected MIXED_ATTACK_AND_FAULT for attack record seq={row['seq']}",
            )
            self.assertEqual(
                row["action"],
                "SAFE_MODE",
                f"Expected SAFE_MODE action for attack record seq={row['seq']}",
            )

        print("Attack simulation classification test passed.")


if __name__ == "__main__":
    unittest.main()