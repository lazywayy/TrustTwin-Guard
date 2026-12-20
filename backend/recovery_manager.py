from dataclasses import dataclass
from enum import Enum
from typing import List

class SystemState(str, Enum):
    NORMAL = "NORMAL"
    SUSPICIOUS = "SUSPICIOUS"
    FAULT_OR_ATTACK_SUSPECTED = "FAULT_OR_ATTACK_SUSPECTED"
    SAFE_OR_DEGRADED_MODE = "SAFE_OR_DEGRADED_MODE"
    RECOVERY_VERIFICATION = "RECOVERY_VERIFICATION"

@dataclass
class TelemetryObservation:
    validation_status: str
    telemetry_trust: float
    temperature_residual_c: float
    physical_risk: str

class RecoveryManager:
    def __init__(
        self,
        required_clean_window: int = 10,
        max_residual_threshold: float = 5.0,
        min_trust_threshold: float = 0.8,
    ):
        self.state = SystemState.NORMAL
        self.required_clean_window = required_clean_window
        self.max_residual_threshold = max_residual_threshold
        self.min_trust_threshold = min_trust_threshold

        # State tracking
        self.clean_observations_count = 0
        self.suspicious_count = 0

    def step(
        self,
        observation: TelemetryObservation,
        operator_recovery_requested: bool = False,
    ) -> SystemState:
        """
        Transitions the state machine according to the latest observation.
        """
        is_clean = self._is_observation_clean(observation)

        if self.state == SystemState.NORMAL:
            if not is_clean:
                self.suspicious_count += 1
                self.state = SystemState.SUSPICIOUS
            else:
                self.suspicious_count = 0

        elif self.state == SystemState.SUSPICIOUS:
            if observation.validation_status == "REJECTED":
                # Hard security failure triggers fault/attack suspected directly
                self.state = SystemState.FAULT_OR_ATTACK_SUSPECTED
            elif not is_clean:
                self.suspicious_count += 1
                if self.suspicious_count >= 3:
                    self.state = SystemState.FAULT_OR_ATTACK_SUSPECTED
            else:
                # Returns to normal if it was just a transient issue
                self.suspicious_count = 0
                self.state = SystemState.NORMAL

        elif self.state == SystemState.FAULT_OR_ATTACK_SUSPECTED:
            if observation.physical_risk in {"HIGH", "CRITICAL"} or observation.validation_status == "REJECTED":
                self.state = SystemState.SAFE_OR_DEGRADED_MODE
            elif is_clean:
                # If conditions subside, operator can initiate recovery or system waits
                pass

        elif self.state == SystemState.SAFE_OR_DEGRADED_MODE:
            if operator_recovery_requested:
                self.state = SystemState.RECOVERY_VERIFICATION
                self.clean_observations_count = 0

        elif self.state == SystemState.RECOVERY_VERIFICATION:
            if not is_clean:
                # Any failed validation returns to safe mode immediately
                self.state = SystemState.SAFE_OR_DEGRADED_MODE
                self.clean_observations_count = 0
            else:
                self.clean_observations_count += 1
                if self.clean_observations_count >= self.required_clean_window:
                    self.state = SystemState.NORMAL
                    self.clean_observations_count = 0
                    self.suspicious_count = 0

        return self.state

    def _is_observation_clean(self, obs: TelemetryObservation) -> bool:
        if obs.validation_status != "TRUSTED":
            return False
        if obs.telemetry_trust < self.min_trust_threshold:
            return False
        if abs(obs.temperature_residual_c) > self.max_residual_threshold:
            return False
        if obs.physical_risk not in {"LOW"}:
            return False
        return True

    def request_recovery(self) -> bool:
        if self.state == SystemState.SAFE_OR_DEGRADED_MODE:
            self.state = SystemState.RECOVERY_VERIFICATION
            self.clean_observations_count = 0
            return True
        return False
