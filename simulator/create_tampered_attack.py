import csv
from pathlib import Path


INPUT_FILE = Path("data/raw/normal_operation.csv")
OUTPUT_FILE = Path("data/raw/tampered_attack.csv")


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

    if not records:
        raise ValueError("Input CSV contains no records")

    tampered_record = records[0].copy()

    original_temperature = float(tampered_record["temp_c"])

    tampered_record["temp_c"] = str(
        round(original_temperature - 15.0, 3)
    )
    tampered_record["scenario"] = "TAMPERED_TEMPERATURE"

    # Keep the old HMAC so integrity verification fails.
    records[0] = tampered_record

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(records)

    print(f"Tampered dataset saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()