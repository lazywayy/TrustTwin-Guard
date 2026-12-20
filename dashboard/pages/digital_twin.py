from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from theme import get_image_base64


def _dark_layout(fig: go.Figure, title: str, yaxis_title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(color="#f1f5f9", size=15)),
        height=300,
        margin=dict(l=12, r=12, t=42, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#cbd5e1")),
        xaxis=dict(showgrid=False, tickfont=dict(color="#94a3b8")),
        yaxis=dict(title=yaxis_title, gridcolor="rgba(148,163,184,0.12)", tickfont=dict(color="#94a3b8")),
    )
    return fig


def render_page(trusted_df: pd.DataFrame, metrics: dict):
    st.markdown("### 🧊 Digital Twin Monitoring")
    if trusted_df.empty:
        st.info("No telemetry data available.")
        return

    latest = trusted_df.iloc[-1]
    c1, c2 = st.columns([1.0, 1.8], gap="medium")

    with c1:
        with st.container(border=True):
            img_b64 = get_image_base64(Path("dashboard/assets/motor_twin.jpg"))
            if img_b64:
                st.markdown(
                    f'<img src="data:image/jpeg;base64,{img_b64}" style="width:100%;border-radius:10px;border:1px solid rgba(56,189,248,0.2);" />',
                    unsafe_allow_html=True,
                )
            st.markdown(
                f"""
                <div style="margin-top:12px;">
                    <div class="twin-meta-row"><span class="twin-meta-key">Device ID</span><span class="twin-meta-val">{latest.get('device_id', 'N/A')}</span></div>
                    <div class="twin-meta-row"><span class="twin-meta-key">Validation Status</span><span class="twin-meta-val">{latest.get('validation_status', 'N/A')}</span></div>
                    <div class="twin-meta-row"><span class="twin-meta-key">Physical Risk</span><span class="twin-meta-val">{latest.get('physical_risk', 'N/A')}</span></div>
                    <div class="twin-meta-row"><span class="twin-meta-key">Temp Residual</span><span class="twin-meta-val">{latest.get('temperature_residual_c', 'N/A')} °C</span></div>
                    <div class="twin-meta-row" style="border-bottom:none;"><span class="twin-meta-key">Health Score</span><span class="twin-meta-val" style="color:#4ade80;">{metrics['motor_health']}%</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with c2:
        df = trusted_df.copy()
        df["ts"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        df = df.dropna(subset=["ts"]).sort_values("ts")

        with st.container(border=True):
            fig_temp = go.Figure()
            fig_temp.add_trace(go.Scatter(x=df["ts"], y=df["temp_c"], name="Observed Temp (°C)", line=dict(color="#f59e0b", width=2.2)))
            if "predicted_temp_c" in df.columns:
                fig_temp.add_trace(go.Scatter(x=df["ts"], y=df["predicted_temp_c"], name="Twin Predicted (°C)", line=dict(color="#38bdf8", width=2.2, dash="dot")))
            st.plotly_chart(_dark_layout(fig_temp, "Actual vs Digital Twin Predicted Temperature", "Temperature (°C)"), use_container_width=True, config={"displayModeBar": False})

        with st.container(border=True):
            fig_res = go.Figure()
            if "temperature_residual_c" in df.columns:
                fig_res.add_trace(go.Scatter(x=df["ts"], y=df["temperature_residual_c"], name="Residual (°C)", line=dict(color="#a855f7", width=2), fill="tozeroy", fillcolor="rgba(168,85,247,0.15)"))
            st.plotly_chart(_dark_layout(fig_res, "Thermal Residual Drift (Observed - Predicted)", "Residual (°C)"), use_container_width=True, config={"displayModeBar": False})
