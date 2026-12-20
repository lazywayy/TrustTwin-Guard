import csv
from pathlib import Path
import sys

sys.path.append(str(Path("C:/Users/BIT/OneDrive/Desktop/minor/backend")))
from backend.message_security import verify_hmac, generate_hmac

input_path = Path("C:/Users/BIT/OneDrive/Desktop/minor/data/raw/recent_operation.csv")
with input_path.open("r", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        print("Row HMAC:", row["hmac"])
        print("Generated HMAC:", generate_hmac(row))
        print("Verification:", verify_hmac(row, row["hmac"]))
        break
