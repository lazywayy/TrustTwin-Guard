import csv
from pathlib import Path


INPUT_FILE = Path("data/raw/normal_operation.csv")
OUTPUT_FILE = Path("data/raw/replay_attack.csv")


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with INPUT_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as input_file:
        reader = csv.DictReader(input_file)
        fieldnames = reader.fieldnames

        if fieldnames is None:
            raise ValueError("Input CSV has no header")

        records = list(reader)

    if len(records) < 5:
        raise ValueError("At least five records are required")

    # Preserve all signed fields and the original HMAC.
    replayed_record = records[2].copy()

    modified_records = records[:5]
    modified_records.append(replayed_record)

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(modified_records)

    print(f"Replay attack dataset saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()