from dataclasses import dataclass


@dataclass
class TwinState:
    predicted_temp_c: float
    temperature_residual_c: float
    physical_risk: str


class ThermalTwin:
    def __init__(
        self,
        initial_temperature_c: float = 30.0,
        baseline_temperature_c: float = 25.0,
        heating_coefficient: float = 0.08,
        cooling_coefficient: float = 0.015,
    ):
        self.predicted_temperature_c = initial_temperature_c
        self.baseline_temperature_c = baseline_temperature_c
        self.heating_coefficient = heating_coefficient
        self.cooling_coefficient = cooling_coefficient

    def update(
        self,
        current_rms_a: float,
        observed_temperature_c: float,
        delta_time_seconds: float = 1.0,
    ) -> TwinState:
        heating = (
            self.heating_coefficient
            * current_rms_a
            * current_rms_a
        )

        cooling = self.cooling_coefficient * (
            self.predicted_temperature_c
            - self.baseline_temperature_c
        )

        temperature_change = delta_time_seconds * (
            heating - cooling
        )

        self.predicted_temperature_c += temperature_change

        residual = (
            observed_temperature_c
            - self.predicted_temperature_c
        )

        physical_risk = self._calculate_risk(
            observed_temperature_c,
            residual,
            current_rms_a,
        )

        return TwinState(
            predicted_temp_c=round(
                self.predicted_temperature_c,
                3,
            ),
            temperature_residual_c=round(
                residual,
                3,
            ),
            physical_risk=physical_risk,
        )

    @staticmethod
    def _calculate_risk(
        observed_temperature_c: float,
        residual_c: float,
        current_rms_a: float,
    ) -> str:
        if observed_temperature_c >= 80.0:
            return "HIGH"

        if current_rms_a >= 2.0:
            return "HIGH"

        if abs(residual_c) >= 15.0:
            return "MEDIUM"

        if observed_temperature_c >= 60.0:
            return "MEDIUM"

        return "LOW"