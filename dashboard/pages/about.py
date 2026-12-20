import streamlit as st


def render_page():
    st.markdown("### ℹ️ About TrustTwin-Guard")
    with st.container(border=True):
        st.markdown(
            """
            **TrustTwin-Guard** is a low-cost, trust-aware Digital Twin platform for secure predictive maintenance
            of industrial electric motors.

            #### Core Architecture
            1. **Cryptographic Telemetry Validation** — Verifies HMAC-SHA256 signatures, sequence monotonicity, and timestamp freshness to block replay and spoofing attacks.
            2. **Thermal Digital Twin Engine** — Models expected motor temperature from RMS current and ambient conditions to detect physical anomalies and sensor tampering.
            3. **Trust-Aware Decision Engine** — Combines cyber validation with physical residual checks to classify normal operation, physical faults, and likely cyber-telemetry attacks.
            4. **Real-Time Monitoring Dashboard** — Provides live KPIs, Digital Twin synchronization, security scoring, predictive maintenance RUL estimates, and incident audit logs.
            """
        )
