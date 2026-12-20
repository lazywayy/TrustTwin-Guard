from backend.decision_engine import make_decision


def test_valid_normal_telemetry_is_allowed():
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=2.0,
        physical_risk="LOW",
    )

    assert decision.telemetry_trust == 1.0
    assert decision.classification == "NORMAL"
    assert decision.action == "ALLOW"


def test_rejected_telemetry_is_isolated():
    decision = make_decision(
        validation_status="REJECTED",
        temperature_residual_c=0.5,
        physical_risk="LOW",
        validation_reason="Invalid message HMAC",
    )

    assert decision.telemetry_trust == 0.0
    assert (
        decision.classification
        == "CYBER_TELEMETRY_ATTACK_LIKELY"
    )
    assert decision.action == "ISOLATE"


def test_high_physical_risk_creates_warning():
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=4.0,
        physical_risk="HIGH",
    )

    assert decision.classification == "PHYSICAL_FAULT_LIKELY"
    assert decision.action == "WARN"


def test_large_residual_creates_uncertainty():
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=20.0,
        physical_risk="LOW",
    )

    assert decision.classification == "UNKNOWN_OR_UNCERTAIN"
    assert decision.action == "HOLD"


def test_overload_current_risk_is_warned():
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=1.0,
        physical_risk="HIGH",
    )

    assert decision.classification == "PHYSICAL_FAULT_LIKELY"
    assert decision.action == "WARN"


def test_high_risk_with_low_reported_temperature_is_mixed_event():
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=-10.0,
        physical_risk="HIGH",
    )

    assert decision.classification == "MIXED_ATTACK_AND_FAULT"
    assert decision.action == "SAFE_MODE"