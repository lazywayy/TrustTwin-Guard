from backend.twin_engine import ThermalTwin


def test_twin_returns_state():
    twin = ThermalTwin()

    state = twin.update(
        current_rms_a=0.8,
        observed_temperature_c=30.5,
        delta_time_seconds=1.0,
    )

    assert state.predicted_temp_c > 0
    assert isinstance(state.temperature_residual_c, float)
    assert state.physical_risk in {
        "LOW",
        "MEDIUM",
        "HIGH",
    }


def test_high_current_creates_high_risk():
    twin = ThermalTwin()

    state = twin.update(
        current_rms_a=2.5,
        observed_temperature_c=40.0,
        delta_time_seconds=1.0,
    )

    assert state.physical_risk == "HIGH"