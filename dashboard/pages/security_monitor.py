import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from theme import make_security_donut


def render_page(trusted_df: pd.DataFrame, incident_df: pd.DataFrame, metrics: dict):
    st.markdown("### 🛡️ Security Monitor & Threat Detection")
    if trusted_df.empty:
        st.info("No telemetry data available.")
        return

    total = len(trusted_df)
    hmac_pass = int((trusted_df["validation_status"] == "TRUSTED").sum())
    quarantined = int((trusted_df["validation_status"] == "QUARANTINED").sum())
    anomaly = int(trusted_df["physical_risk"].isin(["MEDIUM", "HIGH"]).sum())
    suspicious = int(trusted_df["classification"].isin(["UNKNOWN_OR_UNCERTAIN", "CYBER_TELEMETRY_ATTACK_LIKELY"]).sum())

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    c1.metric("HMAC Integrity Passed", f"{hmac_pass}/{total}")
    c2.metric("Quarantined / Replay", quarantined)
    c3.metric("Physical Anomalies", anomaly)
    c4.metric("Suspicious Telemetry", suspicious)

    left, right = st.columns([1.0, 2.0], gap="medium")
    with left:
        with st.container(border=True):
            st.markdown('<div class="tt-card-title">Overall Security Score</div>', unsafe_allow_html=True)
            st.plotly_chart(make_security_donut(metrics["security_score"]), use_container_width=True, config={"displayModeBar": False})
            st.caption(f"Rejected incident records logged: {metrics['rejected_incidents']}")

    with right:
        with st.container(border=True):
            st.markdown('<div class="tt-card-title">Validation & Classification Breakdown</div>', unsafe_allow_html=True)
            cls_counts = trusted_df["classification"].value_counts().reset_index()
            cls_counts.columns = ["Classification", "Count"]
            fig = go.Figure(
                go.Bar(
                    x=cls_counts["Classification"],
                    y=cls_counts["Count"],
                    marker_color=["#22c55e" if c == "NORMAL" else "#ef4444" for c in cls_counts["Classification"]],
                )
            )
            fig.update_layout(
                height=210,
                margin=dict(l=8, r=8, t=12, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(tickfont=dict(color="#cbd5e1")),
                yaxis=dict(gridcolor="rgba(148,163,184,0.12)", tickfont=dict(color="#94a3b8")),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown('<div class="tt-card-title">Recent Security Checks</div>', unsafe_allow_html=True)
        status_filter = st.multiselect(
            "Filter by Validation Status",
            options=sorted(trusted_df["validation_status"].dropna().unique().tolist()),
            default=sorted(trusted_df["validation_status"].dropna().unique().tolist()),
        )
        filtered = trusted_df[trusted_df["validation_status"].isin(status_filter)] if status_filter else trusted_df
        cols = [c for c in ["timestamp", "device_id", "seq", "validation_status", "validation_reason", "physical_risk", "classification", "action"] if c in filtered.columns]
        st.dataframe(filtered.sort_values("timestamp", ascending=False)[cols].head(50), use_container_width=True, hide_index=True)
