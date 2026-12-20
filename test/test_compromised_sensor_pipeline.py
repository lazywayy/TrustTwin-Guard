import csv
from collections import Counter

from backend import run_pipeline
from simulator import compromised_sensor_simulator


def test_compromised_sensor_pipeline(tmp_path, monkeypatch):
    input_path = tmp_path / "compromised_sensor.csv"
    output_path = tmp_path / "compromised_sensor_decisions.csv"

    monkeypatch.setattr(
        compromised_sensor_simulator,
        "OUTPUT_FILE",
        input_path,
    )
    monkeypatch.setattr(
        compromised_sensor_simulator,
        "NUMBER_OF_SAMPLES",
        40,
    )

    compromised_sensor_simulator.main()

    assert input_path.exists()

    run_pipeline.main(
        input_file_path=input_path,
        output_file_path=output_path,
    )

    assert output_path.exists()

    with output_path.open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        results = list(csv.DictReader(csv_file))

    assert len(results) == 40

    assert all(
        row["validation_status"] == "TRUSTED"
        for row in results
    )

    classification_counts = Counter(
        row["classification"]
        for row in results
    )

    assert classification_counts == {
        "NORMAL": 7,
        "PHYSICAL_FAULT_LIKELY": 14,
        "MIXED_ATTACK_AND_FAULT": 19,
    }

    action_counts = Counter(
        row["action"]
        for row in results
    )

    assert action_counts == {
        "ALLOW": 7,
        "WARN": 14,
        "SAFE_MODE": 19,
    }

    safe_mode_sequences = [
        int(row["seq"])
        for row in results
        if row["action"] == "SAFE_MODE"
    ]

    assert safe_mode_sequences == list(range(22, 41))

    first_safe_mode = next(
        row
        for row in results
        if row["action"] == "SAFE_MODE"
    )

    assert first_safe_mode["physical_risk"] == "HIGH"

    assert (
        float(first_safe_mode["temperature_residual_c"])
        <= -5.0
    )