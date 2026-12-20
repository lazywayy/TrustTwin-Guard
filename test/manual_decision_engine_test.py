#!/usr/bin/env python3

from backend.decision_engine import make_decision

def test_decision_engine():
    # Test 1: Valid normal telemetry should be allowed
    print("Test 1: Valid normal telemetry")
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=2.0,
        physical_risk="LOW",
        validation_reason="",
    )
    print(f"  Trust: {decision.telemetry_trust}")
    print(f"  Classification: {decision.classification}")
    print(f"  Action: {decision.action}")
    print(f"  Reason: {decision.reason}")
    assert decision.classification == "NORMAL"
    assert decision.action == "ALLOW"
    print("  ✅ Passed\n")

    # Test 2: Invalid HMAC should be classified as attack
    print("Test 2: Invalid HMAC")
    decision = make_decision(
        validation_status="REJECTED",
        temperature_residual_c=0.5,
        physical_risk="LOW",
        validation_reason="Invalid message HMAC",
    )
    print(f"  Trust: {decision.telemetry_trust}")
    print(f"  Classification: {decision.classification}")
    print(f"  Action: {decision.action}")
    print(f"  Reason: {decision.reason}")
    assert decision.classification == "CYBER_TELEMETRY_ATTACK_LIKELY"
    assert decision.action == "ISOLATE"
    print("  ✅ Passed\n")

    # Test 3: Duplicate sequence should be uncertain
    print("Test 3: Duplicate sequence")
    decision = make_decision(
        validation_status="QUARANTINED",
        temperature_residual_c=0.5,
        physical_risk="LOW",
        validation_reason="Duplicate or replayed sequence number",
    )
    print(f"  Trust: {decision.telemetry_trust}")
    print(f"  Classification: {decision.classification}")
    print(f"  Action: {decision.action}")
    print(f"  Reason: {decision.reason}")
    assert decision.classification == "UNKNOWN_OR_UNCERTAIN"
    assert decision.action == "HOLD"
    print("  ✅ Passed\n")

    # Test 4: Old timestamp should be uncertain
    print("Test 4: Old timestamp")
    decision = make_decision(
        validation_status="QUARANTINED",
        temperature_residual_c=0.5,
        physical_risk="LOW",
        validation_reason="Message is too old: 35.00 seconds",
    )
    print(f"  Trust: {decision.telemetry_trust}")
    print(f"  Classification: {decision.classification}")
    print(f"  Action: {decision.action}")
    print(f"  Reason: {decision.reason}")
    assert decision.classification == "UNKNOWN_OR_UNCERTAIN"
    assert decision.action == "HOLD"
    print("  ✅ Passed\n")

    # Test 5: High physical risk with low residual
    print("Test 5: High physical risk with low residual")
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=-10.0,
        physical_risk="HIGH",
        validation_reason="",
    )
    print(f"  Trust: {decision.telemetry_trust}")
    print(f"  Classification: {decision.classification}")
    print(f"  Action: {decision.action}")
    print(f"  Reason: {decision.reason}")
    assert decision.classification == "MIXED_ATTACK_AND_FAULT"
    assert decision.action == "SAFE_MODE"
    print("  ✅ Passed\n")

    # Test 6: High physical risk without low residual
    print("Test 6: High physical risk without low residual")
    decision = make_decision(
        validation_status="TRUSTED",
        temperature_residual_c=1.0,
        physical_risk="HIGH",
        validation_reason="",
    )
    print(f"  Trust: {decision.telemetry_trust}")
    print(f"  Classification: {decision.classification}")
    print(f"  Action: {decision.action}")
    print(f"  Reason: {decision.reason}")
    assert decision.classification == "PHYSICAL_FAULT_LIKELY"
    assert decision.action == "WARN"
    print("  ✅ Passed\n")

    print("All tests passed!")

if __name__ == "__main__":
    test_decision_engine()