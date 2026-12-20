from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from theme import get_image_base64, make_security_donut, make_sparkline


def _render_kpi_card(
    col,
    card_class: str,
    icon: str,
    label: str,
    value: str,
    delta_text: str,
    delta_class: str,
    spark_vals: list,
    spark_color: str,
    spark_fill: str,
    key: str,
):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card {card_class}">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                    <div>
                        <div class="kpi-label">{icon} &nbsp;{label}</div>
                        <div class="kpi-value">{value}</div>
                        <div class="{delta_class}">{delta_text}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            make_sparkline(spark_vals, spark_color, spark_fill),
            use_container_width=True,
            config={"displayModeBar": False},
            key=key,
        )


def _filter_by_range(df: pd.DataFrame, range_key: str) -> pd.DataFrame:
    if df.empty or "timestamp" not in df.columns:
        return df
    out = df.copy()
    out["ts"] = pd.to_datetime(out["timestamp"], utc=True, errors="coerce")
    out = out.dropna(subset=["ts"]).sort_values("ts")
    if out.empty or range_key == "All":
        return out
    latest_ts = out["ts"].iloc[-1]
    deltas = {
        "1h": pd.Timedelta(hours=1),
        "6h": pd.Timedelta(hours=6),
        "24h": pd.Timedelta(hours=24),
        "7d": pd.Timedelta(days=7),
    }
    filtered = out[out["ts"] >= latest_ts - deltas.get(range_key, pd.Timedelta(hours=1))]
    return filtered if not filtered.empty else out


def render_page(trusted_df: pd.DataFrame, incident_df: pd.DataFrame, metrics: dict):
    # --- ROW 1: 4 KPI CARDS ---
    k1, k2, k3, k4 = st.columns(4, gap="medium")

    tail_df = trusted_df.tail(25) if not trusted_df.empty else pd.DataFrame()
    health_spark = (
        (tail_df["telemetry_trust"].fillna(1.0) * 100).tolist()
        if "telemetry_trust" in tail_df.columns and not tail_df.empty
        else [96, 97, 97.5, 98, 98.2, 98.7]
    )
    sec_spark = (
        [100 if s == "TRUSTED" else 40 for s in tail_df["validation_status"].tolist()]
        if "validation_status" in tail_df.columns and not tail_df.empty
        else [95, 98, 99, 100, 100, 100]
    )
    temp_spark = (
        tail_df["temp_c"].dropna().tolist()
        if "temp_c" in tail_df.columns and not tail_df.empty
        else [36.8, 36.6, 36.9, 36.5, 36.4]
    )
    power_spark = (
        (tail_df["current_rms_a"].dropna() * 0.59).tolist()
        if "current_rms_a" in tail_df.columns and not tail_df.empty
        else [2.9, 2.85, 2.95, 2.82, 2.8]
    )

    sec_ok = metrics["security_status"] == "Secure"
    sec_sub = "● No Threats Detected" if sec_ok else f"● {metrics['threats']} Threat(s) Detected"

    _render_kpi_card(
        k1,
        "kpi-blue",
        "⚙️",
        "Motor Health",
        f"{metrics['motor_health']}%",
        f"↑ {metrics['health_delta']}",
        "kpi-delta-up",
        health_spark,
        "#3b82f6",
        "rgba(59,130,246,0.18)",
        "spark_health",
    )
    _render_kpi_card(
        k2,
        "kpi-green",
        "🛡️",
        "Security Status",
        metrics["security_status"],
        sec_sub,
        "kpi-delta-up" if sec_ok else "kpi-delta-crit",
        sec_spark,
        "#22c55e" if sec_ok else "#ef4444",
        "rgba(34,197,94,0.18)" if sec_ok else "rgba(239,68,68,0.18)",
        "spark_sec",
    )
    _render_kpi_card(
        k3,
        "kpi-orange",
        "🌡️",
        "Avg Temperature",
        f"{metrics['avg_temp']} °C",
        f"↓ {metrics['temp_delta']}",
        "kpi-delta-down",
        temp_spark,
        "#f59e0b",
        "rgba(245,158,11,0.18)",
        "spark_temp",
    )
    _render_kpi_card(
        k4,
        "kpi-purple",
        "⚡",
        "Power Consumption",
        f"{metrics['power_kw']} kW",
        f"{metrics['power_delta']}",
        "kpi-delta-warn",
        power_spark,
        "#a855f7",
        "rgba(168,85,247,0.18)",
        "spark_power",
    )

    # --- ROW 2: DIGITAL TWIN OVERVIEW & REAL-TIME METRICS ---
    left_col, right_col = st.columns([1.0, 1.15], gap="medium")

    with left_col:
        with st.container(border=True):
            h_left, h_right = st.columns([3, 1])
            h_left.markdown('<div class="tt-card-title">🧊 Digital Twin Overview</div>', unsafe_allow_html=True)
            h_right.markdown(
                '<div style="text-align:right;font-size:12.5px;color:#4ade80;font-weight:600;">● Live Sync</div>',
                unsafe_allow_html=True,
            )

            img_col, meta_col = st.columns([1.05, 1.0], gap="medium")
            with img_col:
                motor_img_b64 = get_image_base64(Path("dashboard/assets/motor_twin.jpg"))
                if motor_img_b64:
                    st.markdown(
                        f"""
                        <div style="border-radius:10px;overflow:hidden;border:1px solid rgba(56,189,248,0.22);background:#0b1324;">
                            <img src="data:image/jpeg;base64,{motor_img_b64}" style="width:100%;display:block;object-fit:cover;" />
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.info("Motor twin image not found.")

            with meta_col:
                mode_pill = "pill-normal" if metrics["operating_mode"] == "Normal" else "pill-alert"
                st.markdown(
                    f"""
                    <div class="twin-meta-row">
                        <span class="twin-meta-key">Motor ID</span>
                        <span class="twin-meta-val">{metrics['motor_id']}</span>
                    </div>
                    <div class="twin-meta-row">
                        <span class="twin-meta-key">Model</span>
                        <span class="twin-meta-val">{metrics['model']}</span>
                    </div>
                    <div class="twin-meta-row">
                        <span class="twin-meta-key">Operating Mode</span>
                        <span class="{mode_pill}">{metrics['operating_mode']}</span>
                    </div>
                    <div class="twin-meta-row" style="border-bottom:none;">
                        <span class="twin-meta-key">Health Score</span>
                        <span class="twin-meta-val" style="color:#4ade80;">{metrics['motor_health']}%</span>
                    </div>
                    <div class="twin-progress-bg">
                        <div class="twin-progress-fill" style="width:{metrics['motor_health']}%;"></div>
                    </div>
                    <div class="twin-sync-box">
                        <span style="font-size:18px;">✅</span>
                        <div>
                            <div style="color:#f8fafc;font-weight:600;">Digital Twin Synchronized</div>
                            <div style="color:#94a3b8;font-size:11.5px;">at {metrics['sync_time']}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with right_col:
        with st.container(border=True):
            rt_head, rt_btns = st.columns([1.1, 1.4])
            rt_head.markdown('<div class="tt-card-title">📈 Real-Time Metrics</div>', unsafe_allow_html=True)
            with rt_btns:
                b_cols = st.columns(5)
                for idx, rng in enumerate(["1h", "6h", "24h", "7d", "All"]):
                    active = st.session_state.metric_range == rng
                    if b_cols[idx].button(
                        rng,
                        key=f"rng_{rng}",
                        type="primary" if active else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state.metric_range = rng
                        st.rerun()

            chart_df = _filter_by_range(trusted_df, st.session_state.metric_range)
            fig_rt = go.Figure()
            if not chart_df.empty:
                fig_rt.add_trace(
                    go.Scatter(
                        x=chart_df["ts"],
                        y=chart_df["temp_c"],
                        name="Temperature (°C)",
                        mode="lines+markers",
                        line=dict(color="#f59e0b", width=2.2),
                        marker=dict(size=4),
                    )
                )
                fig_rt.add_trace(
                    go.Scatter(
                        x=chart_df["ts"],
                        y=chart_df["vib_rms_g"] * 100.0,
                        name="Vibration (x0.01 g)",
                        mode="lines+markers",
                        line=dict(color="#3b82f6", width=2.2),
                        marker=dict(size=4),
                    )
                )
                fig_rt.add_trace(
                    go.Scatter(
                        x=chart_df["ts"],
                        y=chart_df["current_rms_a"],
                        name="Current (A)",
                        mode="lines+markers",
                        line=dict(color="#10b981", width=2.2),
                        marker=dict(size=4),
                    )
                )

            fig_rt.update_layout(
                height=230,
                margin=dict(l=8, r=8, t=28, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="center",
                    x=0.5,
                    font=dict(color="#cbd5e1", size=11),
                ),
                xaxis=dict(showgrid=False, tickfont=dict(color="#94a3b8", size=10)),
                yaxis=dict(
                    gridcolor="rgba(148,163,184,0.12)",
                    tickfont=dict(color="#94a3b8", size=10),
                ),
            )
            st.plotly_chart(fig_rt, use_container_width=True, config={"displayModeBar": False})

    # --- ROW 3: SECURITY & THREAT DETECTION | PREDICTIVE MAINTENANCE | RECENT EVENTS ---
    c_sec, c_pred, c_evt = st.columns([1.05, 1.0, 1.05], gap="medium")

    with c_sec:
        with st.container(border=True):
            s_top1, s_top2 = st.columns([2.2, 1])
            s_top1.markdown('<div class="tt-card-title">🛡️ Security & Threat Detection</div>', unsafe_allow_html=True)
            with s_top2:
                st.markdown('<div class="small-nav-btn" style="text-align:right;">', unsafe_allow_html=True)
                if st.button("View Logs →", key="goto_sec"):
                    st.session_state.active_page = "Security Monitor"
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

            d_col, list_col = st.columns([0.95, 1.25])
            with d_col:
                st.plotly_chart(
                    make_security_donut(metrics["security_score"]),
                    use_container_width=True,
                    config={"displayModeBar": False},
                    key="sec_donut_main",
                )
            with list_col:
                no_intrusion = "✅" if metrics["threats"] == 0 else "⚠️"
                no_anom = "✅" if metrics["anomalies"] == 0 else "⚠️"
                no_susp = "✅" if metrics["rejected_incidents"] == 0 else "ℹ️"
                st.markdown(
                    f"""
                    <div style="padding-top:8px;">
                        <div class="sec-check-item">{no_intrusion} <span>{'No Intrusion Detected' if metrics['threats']==0 else f"{metrics['threats']} Attack(s) Flagged"}</span></div>
                        <div class="sec-check-item">{no_anom} <span>{'No Anomalies in Telemetry' if metrics['anomalies']==0 else f"{metrics['anomalies']} Physical Risk(s)"}</span></div>
                        <div class="sec-check-item">{no_susp} <span>{'No Suspicious Activity' if metrics['rejected_incidents']==0 else f"{metrics['rejected_incidents']} Rejected Packets"}</span></div>
                        <div class="sec-check-item">✅ <span>Integrity Verified (HMAC)</span></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            if metrics["threats"] == 0:
                st.markdown(
                    '<div class="sec-banner-ok">✅ <span>System is under normal security state.</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="sec-banner-warn">🚨 <span>Security alert: inspect Security Monitor.</span></div>',
                    unsafe_allow_html=True,
                )

    with c_pred:
        with st.container(border=True):
            st.markdown('<div class="tt-card-title">📈 Predictive Maintenance</div>', unsafe_allow_html=True)
            threshold = st.session_state.health_threshold
            fig_pm = go.Figure()
            if not trusted_df.empty and "telemetry_trust" in trusted_df.columns:
                pm_df = trusted_df.tail(30).copy()
                pm_df["health_idx"] = (pm_df["telemetry_trust"].fillna(1.0) * 100.0).clip(0, 100)
                x_vals = list(range(len(pm_df)))
                fig_pm.add_trace(
                    go.Scatter(
                        x=x_vals,
                        y=pm_df["health_idx"],
                        name="Health Index",
                        mode="lines",
                        line=dict(color="#3b82f6", width=2.5),
                    )
                )
                fig_pm.add_trace(
                    go.Scatter(
                        x=[x_vals[0], x_vals[-1]],
                        y=[threshold, threshold],
                        name="Threshold",
                        mode="lines",
                        line=dict(color="#ef4444", width=1.8, dash="dash"),
                    )
                )
            fig_pm.update_layout(
                height=165,
                margin=dict(l=8, r=8, t=24, b=8),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="center",
                    x=0.5,
                    font=dict(color="#cbd5e1", size=10.5),
                ),
                xaxis=dict(showgrid=False, tickfont=dict(color="#94a3b8", size=10)),
                yaxis=dict(
                    range=[0, 108],
                    gridcolor="rgba(148,163,184,0.12)",
                    tickfont=dict(color="#94a3b8", size=10),
                ),
            )
            st.plotly_chart(fig_pm, use_container_width=True, config={"displayModeBar": False})

            st.markdown(
                f"""
                <div style="display:flex;align-items:center;gap:10px;padding-top:4px;border-top:1px solid rgba(148,163,184,0.1);">
                    <span style="font-size:20px;">🕒</span>
                    <div>
                        <div style="font-size:12px;color:#94a3b8;">Estimated Time to Failure</div>
                        <div style="font-size:16px;font-weight:700;color:#4ade80;">{metrics['ttf_hours']}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with c_evt:
        with st.container(border=True):
            e_top1, e_top2 = st.columns([2.2, 1])
            e_top1.markdown('<div class="tt-card-title">🔔 Recent Events</div>', unsafe_allow_html=True)
            with e_top2:
                st.markdown('<div class="small-nav-btn" style="text-align:right;">', unsafe_allow_html=True)
                if st.button("View All →", key="goto_events"):
                    st.session_state.active_page = "Incident Logs"
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

            events_html = []
            if not trusted_df.empty:
                recent_rows = trusted_df.tail(4).iloc[::-1]
                for _, row in recent_rows.iterrows():
                    ts_val = pd.to_datetime(row.get("timestamp"), utc=True, errors="coerce")
                    t_str = ts_val.strftime("%H:%M:%S") if pd.notna(ts_val) else "--:--:--"
                    cls_val = str(row.get("classification", "NORMAL"))
                    dot = "🟢" if cls_val == "NORMAL" else ("🟠" if "UNCERTAIN" in cls_val else "🔴")
                    reason = str(row.get("decision_reason", "Telemetry verified."))
                    events_html.append(
                        f'<div class="event-row"><span>{dot}</span><span class="event-time">{t_str}</span><span class="event-text">{reason}</span></div>'
                    )
            if not incident_df.empty:
                inc_row = incident_df.iloc[-1]
                ts_val = pd.to_datetime(inc_row.get("timestamp"), utc=True, errors="coerce")
                t_str = ts_val.strftime("%H:%M:%S") if pd.notna(ts_val) else "--:--:--"
                scen = str(inc_row.get("scenario", inc_row.get("validation_reason", "Security incident")))
                events_html.append(
                    f'<div class="event-row" style="border-bottom:none;"><span>🔵</span><span class="event-time">{t_str}</span><span class="event-text">Incident logged: {scen}</span></div>'
                )

            if not events_html:
                events_html.append('<div class="event-row"><span>🟢</span><span class="event-time">--:--:--</span><span class="event-text">System initialized.</span></div>')

            st.markdown("".join(events_html[:5]), unsafe_allow_html=True)
