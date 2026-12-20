#!/usr/bin/env python3

import csv
from pathlib import Path
import sys

sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor/backend")))
from backend.telemetry_validator import validate_record

# Sample data with recent timestamps
input_path = Path("C:/Users/BIT/OneDrive/Desktop/minor/data/raw/recent_operation.csv")

with input_path.open("r", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    previous_sequence = None
    for row in reader:
        print(f"Processing sequence: {row['seq']}")
        status, reason = validate_record(row, previous_sequence)
        print(f"Validation status: {status}, Reason: {reason}")
        if status in {"TRUSTED", "DEGRADED"}:
            previous_sequence = int(row["seq"])
        print()