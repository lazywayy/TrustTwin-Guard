import argparse
import csv
import sys
from pathlib import Path

# Ensure the project root is on sys.path so the script can be run
# directly (e.g. `python backend/run_pipeline.py`) from any working
# directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.decision_engine import make_decision
from backend.telemetry_validator import validate_record
from backend.twin_engine import ThermalTwin


INPUT_FILE = Path("data/raw/normal_operation.csv")
OUTPUT_FILE = Path("data/trusted/pipeline_decisions.csv")

OUTPUT_FIELDS = [
    "device_id",
    "seq",
    "timestamp",
    "temp_c",
    "current_rms_a",
    "vib_rms_g",
    "hmac",
    "validation_status",
    "validation_reason",
    "predicted_temp_c",
    "temperature_residual_c",
    "physical_risk",
    "telemetry_trust",
    "classification",
    "action",
    "decision_reason",
]


def main(
    input_file_path: Path | None = None,
    output_file_path: Path | None = None,
) -> None:
    input_path = (
        INPUT_FILE if input_file_path is None else input_file_path
    )
    output_path = (
        OUTPUT_FILE if output_file_path is None else output_file_path
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    twin = ThermalTwin()
    previous_sequence = None
    trusted_count = 0
    nontrusted_count = 0

    with (
        input_path.open(
            "r", newline="", encoding="utf-8"
        ) as input_file,
        output_path.open(
            "w", newline="", encoding="utf-8"
        ) as output_file,
    ):
        reader = csv.DictReader(input_file)
        writer = csv.DictWriter(
            output_file,
            fieldnames=OUTPUT_FIELDS,
        )
        writer.writeheader()

        for record in reader:
            validation_status, validation_reason = validate_record(
                record,
                previous_sequence,
            )

            try:
                sequence_number = int(record["seq"])
            except (KeyError, TypeError, ValueError):
                sequence_number = None

            # A valid gap advances sequence tracking, but rejected
            # and quarantined records cannot advance it.
            if (
                validation_status in {"TRUSTED", "DEGRADED"}
                and sequence_number is not None
            ):
                previous_sequence = sequence_number

            predicted_temp = ""
            residual = ""
            physical_risk = "UNKNOWN"

            # Only TRUSTED telemetry can update the twin.
            if validation_status == "TRUSTED":
                twin_state = twin.update(
                    current_rms_a=float(record["current_rms_a"]),
                    observed_temperature_c=float(record["temp_c"]),
                    delta_time_seconds=(
                        int(record["sample_window_ms"]) / 1000.0
                    ),
                )

                predicted_temp = twin_state.predicted_temp_c
                residual = twin_state.temperature_residual_c
                physical_risk = twin_state.physical_risk

                trusted_count += 1
            else:
                nontrusted_count += 1

            decision = make_decision(
                validation_status=validation_status,
                temperature_residual_c=(
                    float(residual) if residual != "" else 0.0
                ),
                physical_risk=physical_risk,
                validation_reason=validation_reason,
            )

            writer.writerow(
                {
                    "device_id": record.get("device_id", ""),
                    "seq": record.get("seq", ""),
                    "timestamp": record.get("timestamp", ""),
                    "temp_c": record.get("temp_c", ""),
                    "current_rms_a": record.get("current_rms_a", ""),
                    "vib_rms_g": record.get("vib_rms_g", ""),
                    "hmac": record.get("hmac", ""),
                    "validation_status": validation_status,
                    "validation_reason": validation_reason,
                    "predicted_temp_c": predicted_temp,
                    "temperature_residual_c": residual,
                    "physical_risk": physical_risk,
                    "telemetry_trust": decision.telemetry_trust,
                    "classification": decision.classification,
                    "action": decision.action,
                    "decision_reason": decision.reason,
                }
            )

            print(
                f"seq={record.get('seq')} | "
                f"validation={validation_status} | "
                f"reason={validation_reason} | "
                f"classification={decision.classification} | "
                f"action={decision.action}"
            )

    print(f"\nTrusted records processed: {trusted_count}")
    print(f"Non-trusted records processed: {nontrusted_count}")
    print(f"Pipeline decisions saved to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run the TrustTwin-Guard telemetry pipeline."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=INPUT_FILE,
        help="Input telemetry CSV.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_FILE,
        help="Output decisions CSV.",
    )

    args = parser.parse_args()

    main(
        input_file_path=args.input,
        output_file_path=args.output,
    )