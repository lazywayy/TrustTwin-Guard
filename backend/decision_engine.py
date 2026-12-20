from dataclasses import dataclass


@dataclass
class TrustDecision:
    telemetry_trust: float
    classification: str
    action: str
    reason: str


def calculate_telemetry_trust(
    validation_status: str,
    temperature_residual_c: float,
    physical_risk: str,
) -> float:
    if validation_status == "REJECTED":
        return 0.0

    if validation_status == "QUARANTINED":
        return 0.1

    trust = 1.0

    if validation_status == "DEGRADED":
        trust -= 0.25

    if abs(temperature_residual_c) >= 15.0:
        trust -= 0.25

    if physical_risk == "MEDIUM":
        trust -= 0.10

    if physical_risk == "HIGH":
        trust -= 0.20

    return round(max(0.0, min(1.0, trust)), 3)


def make_decision(
    validation_status: str,
    temperature_residual_c: float,
    physical_risk: str,
    validation_reason: str = "",
) -> TrustDecision:
    telemetry_trust = calculate_telemetry_trust(
        validation_status=validation_status,
        temperature_residual_c=temperature_residual_c,
        physical_risk=physical_risk,
    )

    if validation_status in {"REJECTED", "QUARANTINED"}:
        if validation_reason == "Invalid message HMAC":
            return TrustDecision(
                telemetry_trust=telemetry_trust,
                classification="CYBER_TELEMETRY_ATTACK_LIKELY",
                action="ISOLATE",
                reason="Invalid HMAC: potential integrity/security incident",
            )
        elif validation_reason == "Duplicate or replayed sequence number":
            return TrustDecision(
                telemetry_trust=telemetry_trust,
                classification="UNKNOWN_OR_UNCERTAIN",
                action="HOLD",
                reason="Duplicate/replayed sequence number detected",
            )
        elif validation_reason == "Invalid timestamp format" or validation_reason.startswith("Message is too old"):
            return TrustDecision(
                telemetry_trust=telemetry_trust,
                classification="UNKNOWN_OR_UNCERTAIN",
                action="HOLD",
                reason="Old timestamp: could be delayed data",
            )
        else:
            return TrustDecision(
                telemetry_trust=telemetry_trust,
                classification="UNKNOWN_OR_UNCERTAIN",
                action="HOLD",
                reason=f"Validation failed: {validation_reason}",
            )

    if (
        physical_risk == "HIGH"
        and temperature_residual_c <= -5.0
    ):
        return TrustDecision(
            telemetry_trust=telemetry_trust,
            classification="MIXED_ATTACK_AND_FAULT",
            action="SAFE_MODE",
            reason=(
                "High physical risk with temperature below "
                "twin prediction"
            ),
        )

    if physical_risk == "HIGH":
        return TrustDecision(
            telemetry_trust=telemetry_trust,
            classification="PHYSICAL_FAULT_LIKELY",
            action="WARN",
            reason="High physical risk detected",
        )

    if abs(temperature_residual_c) >= 15.0:
        return TrustDecision(
            telemetry_trust=telemetry_trust,
            classification="UNKNOWN_OR_UNCERTAIN",
            action="HOLD",
            reason=(
                "Observed temperature disagrees with twin prediction"
            ),
        )

    if validation_status == "DEGRADED":
        return TrustDecision(
            telemetry_trust=telemetry_trust,
            classification="UNKNOWN_OR_UNCERTAIN",
            action="HOLD",
            reason="Telemetry quality is degraded",
        )

    return TrustDecision(
        telemetry_trust=telemetry_trust,
        classification="NORMAL",
        action="ALLOW",
        reason="Telemetry and physical state are consistent",
    )