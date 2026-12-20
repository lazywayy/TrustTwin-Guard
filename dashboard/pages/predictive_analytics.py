import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_page(trusted_df: pd.DataFrame, metrics: dict):
    st.markdown("### 📊 Predictive Analytics & Maintenance")
    if trusted_df.empty:
        st.info("No telemetry data available.")
        return

    df = trusted_df.copy()
    df["ts"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df = df.dropna(subset=["ts"]).sort_values("ts")

    m1, m2, m3 = st.columns(3, gap="medium")
    m1.metric("Motor Health Index", f"{metrics['motor_health']}%", metrics["health_delta"])
    m2.metric("Estimated Time to Failure", metrics["ttf_hours"])
    m3.metric("Alert Threshold", f"{st.session_state.health_threshold}%")

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(border=True):
            fig_temp = go.Figure()
            fig_temp.add_trace(go.Scatter(x=df["ts"], y=df["temp_c"], name="Actual Temp (°C)", line=dict(color="#f59e0b", width=2)))
            if "predicted_temp_c" in df.columns:
                fig_temp.add_trace(go.Scatter(x=df["ts"], y=df["predicted_temp_c"], name="Predicted Temp (°C)", line=dict(color="#38bdf8", width=2, dash="dash")))
            fig_temp.update_layout(
                title="Thermal Trend vs Digital Twin Prediction",
                height=300,
                margin=dict(l=8, r=8, t=38, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(showgrid=False, tickfont=dict(color="#94a3b8")),
                yaxis=dict(gridcolor="rgba(148,163,184,0.12)", tickfont=dict(color="#94a3b8")),
            )
            st.plotly_chart(fig_temp, use_container_width=True, config={"displayModeBar": False})

    with c2:
        with st.container(border=True):
            fig_trust = go.Figure()
            if "telemetry_trust" in df.columns:
                health_series = (df["telemetry_trust"].fillna(1.0) * 100.0).clip(0, 100)
                fig_trust.add_trace(go.Scatter(x=df["ts"], y=health_series, name="Health Index (%)", line=dict(color="#3b82f6", width=2.2)))
                fig_trust.add_hline(y=st.session_state.health_threshold, line_dash="dash", line_color="#ef4444", annotation_text="Threshold")
            fig_trust.update_layout(
                title="Health Index vs Failure Threshold",
                height=300,
                margin=dict(l=8, r=8, t=38, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(showgrid=False, tickfont=dict(color="#94a3b8")),
                yaxis=dict(range=[0, 108], gridcolor="rgba(148,163,184,0.12)", tickfont=dict(color="#94a3b8")),
            )
            st.plotly_chart(fig_trust, use_container_width=True, config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown('<div class="tt-card-title">Maintenance Recommendations</div>', unsafe_allow_html=True)
        latest_trust = float(df.iloc[-1].get("telemetry_trust", 1.0) or 1.0) * 100.0
        if latest_trust < st.session_state.health_threshold:
            st.error("Health index dropped below threshold. Schedule immediate motor inspection and verify sensor integrity.")
        elif latest_trust < 90:
            st.warning("Minor degradation or telemetry drift detected. Monitor vibration and thermal residuals closely.")
        else:
            st.success("Motor operating within healthy parameters. No immediate maintenance required.")
