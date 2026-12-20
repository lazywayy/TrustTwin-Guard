import base64
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def get_image_base64(path: Path) -> str:
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def inject_custom_css():
    st.markdown(
        """
        <style>
        /* Hide default Streamlit multipage sidebar nav & top decoration */
        [data-testid="stSidebarNav"] { display: none !important; }
        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 0.5rem !important;
        }
        #MainMenu, footer { visibility: hidden; }

        /* Main app background */
        .stApp {
            background: radial-gradient(circle at 20% 0%, #0d1930 0%, #070d19 55%, #050912 100%);
            color: #e2e8f0;
        }
        .block-container {
            padding-top: 1.1rem !important;
            padding-bottom: 1.5rem !important;
            padding-left: 1.6rem !important;
            padding-right: 1.6rem !important;
            max-width: 100% !important;
        }

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #081020 0%, #060b16 100%) !important;
            border-right: 1px solid rgba(56, 189, 248, 0.12) !important;
            min-width: 245px !important;
            max-width: 245px !important;
        }
        section[data-testid="stSidebar"] > div {
            padding-top: 1rem !important;
        }

        /* Sidebar brand */
        .tt-brand {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 4px 6px 14px 6px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.12);
            margin-bottom: 14px;
        }
        .tt-brand-icon {
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: linear-gradient(135deg, #1d4ed8 0%, #0284c7 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 19px;
            box-shadow: 0 0 14px rgba(37, 99, 235, 0.45);
        }
        .tt-brand-title {
            font-size: 17px;
            font-weight: 700;
            color: #f8fafc;
            line-height: 1.15;
        }
        .tt-brand-sub {
            font-size: 11px;
            color: #94a3b8;
        }

        /* Sidebar nav buttons */
        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            text-align: left !important;
            justify-content: flex-start !important;
            background: transparent !important;
            border: 1px solid transparent !important;
            color: #cbd5e1 !important;
            border-radius: 9px !important;
            padding: 0.52rem 0.8rem !important;
            font-size: 14px !important;
            font-weight: 500 !important;
            margin-bottom: 2px !important;
            transition: all 0.15s ease;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(30, 58, 138, 0.28) !important;
            color: #ffffff !important;
            border-color: rgba(59, 130, 246, 0.25) !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #1d4ed8 0%, #2563eb 100%) !important;
            color: #ffffff !important;
            border: 1px solid rgba(96, 165, 250, 0.45) !important;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
        }

        /* Sidebar bottom system status card */
        .tt-sys-status {
            margin-top: 28px;
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.16);
            border-radius: 12px;
            padding: 12px 14px;
        }
        .tt-sys-row {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 12.5px;
            color: #94a3b8;
        }
        .tt-dot-green {
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #22c55e;
            box-shadow: 0 0 8px #22c55e;
            display: inline-block;
        }
        .tt-dot-red {
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #ef4444;
            box-shadow: 0 0 8px #ef4444;
            display: inline-block;
        }
        .tt-sys-online {
            color: #22c55e;
            font-weight: 600;
            font-size: 13px;
            margin-top: 2px;
        }
        .tt-sys-uptime {
            color: #64748b;
            font-size: 11.5px;
            margin-top: 6px;
        }

        /* Top Header Bar */
        .tt-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 14px;
            margin-bottom: 14px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.12);
        }
        .tt-header-title {
            font-size: 24px;
            font-weight: 700;
            color: #f8fafc;
            letter-spacing: -0.01em;
            line-height: 1.15;
        }
        .tt-header-sub {
            font-size: 13px;
            color: #94a3b8;
            margin-top: 2px;
        }
        .tt-header-right {
            display: flex;
            align-items: center;
            gap: 16px;
            font-size: 13px;
            color: #cbd5e1;
        }
        .tt-live-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            color: #4ade80;
            font-weight: 600;
        }
        .tt-avatar {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            background: linear-gradient(135deg, #2563eb 0%, #38bdf8 100%);
            color: white;
            font-weight: 700;
            font-size: 12px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
        }

        /* Generic dark card */
        .tt-card {
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(10, 17, 32, 0.96) 100%);
            border: 1px solid rgba(56, 189, 248, 0.16);
            border-radius: 12px;
            padding: 14px 16px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
        }
        .tt-card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        .tt-card-title {
            font-size: 15px;
            font-weight: 600;
            color: #f1f5f9;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        /* KPI Cards */
        .kpi-card {
            border-radius: 12px;
            padding: 12px 14px 8px 14px;
            background: linear-gradient(180deg, rgba(17, 24, 39, 0.92) 0%, rgba(10, 16, 29, 0.95) 100%);
            border: 1px solid rgba(148, 163, 184, 0.18);
            min-height: 112px;
        }
        .kpi-blue { border-color: rgba(59, 130, 246, 0.45); background: linear-gradient(135deg, rgba(30, 58, 138, 0.28) 0%, rgba(10, 16, 29, 0.95) 75%); }
        .kpi-green { border-color: rgba(34, 197, 94, 0.45); background: linear-gradient(135deg, rgba(20, 83, 45, 0.28) 0%, rgba(10, 16, 29, 0.95) 75%); }
        .kpi-orange { border-color: rgba(245, 158, 11, 0.45); background: linear-gradient(135deg, rgba(120, 53, 15, 0.28) 0%, rgba(10, 16, 29, 0.95) 75%); }
        .kpi-purple { border-color: rgba(168, 85, 247, 0.45); background: linear-gradient(135deg, rgba(88, 28, 135, 0.28) 0%, rgba(10, 16, 29, 0.95) 75%); }

        .kpi-label { font-size: 12px; color: #94a3b8; font-weight: 500; }
        .kpi-value { font-size: 26px; font-weight: 700; color: #f8fafc; line-height: 1.15; margin-top: 2px; }
        .kpi-delta-up { font-size: 11.5px; color: #4ade80; margin-top: 3px; }
        .kpi-delta-down { font-size: 11.5px; color: #60a5fa; margin-top: 3px; }
        .kpi-delta-warn { font-size: 11.5px; color: #fbbf24; margin-top: 3px; }
        .kpi-delta-crit { font-size: 11.5px; color: #f87171; margin-top: 3px; }

        /* Digital Twin metadata rows */
        .twin-meta-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 6px 0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.09);
            font-size: 13px;
        }
        .twin-meta-key { color: #94a3b8; }
        .twin-meta-val { color: #f8fafc; font-weight: 600; }
        .pill-normal {
            background: rgba(34, 197, 94, 0.16);
            color: #4ade80;
            border: 1px solid rgba(34, 197, 94, 0.35);
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
        }
        .pill-alert {
            background: rgba(239, 68, 68, 0.16);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.35);
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
        }
        .twin-progress-bg {
            width: 100%;
            height: 7px;
            background: rgba(148, 163, 184, 0.18);
            border-radius: 999px;
            overflow: hidden;
            margin: 8px 0 12px 0;
        }
        .twin-progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
            border-radius: 999px;
        }
        .twin-sync-box {
            background: rgba(16, 185, 129, 0.08);
            border: 1px solid rgba(16, 185, 129, 0.24);
            border-radius: 9px;
            padding: 9px 12px;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 12.5px;
        }

        /* Security checklist & banner */
        .sec-check-item {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 12.5px;
            color: #e2e8f0;
            margin-bottom: 8px;
        }
        .sec-banner-ok {
            margin-top: 10px;
            background: rgba(16, 185, 129, 0.1);
            border: 1px solid rgba(16, 185, 129, 0.28);
            border-radius: 9px;
            padding: 9px 12px;
            color: #4ade80;
            font-size: 12.5px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .sec-banner-warn {
            margin-top: 10px;
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid rgba(239, 68, 68, 0.3);
            border-radius: 9px;
            padding: 9px 12px;
            color: #f87171;
            font-size: 12.5px;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        /* Recent events timeline */
        .event-row {
            display: flex;
            align-items: flex-start;
            gap: 10px;
            padding: 7px 0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.08);
            font-size: 12.5px;
        }
        .event-time {
            color: #94a3b8;
            font-family: monospace;
            font-size: 11.5px;
            min-width: 58px;
        }
        .event-text { color: #e2e8f0; line-height: 1.35; }

        /* Compact link-like buttons inside cards */
        .small-nav-btn .stButton > button {
            background: transparent !important;
            border: none !important;
            color: #38bdf8 !important;
            padding: 0 4px !important;
            font-size: 12.5px !important;
            font-weight: 600 !important;
        }
        .small-nav-btn .stButton > button:hover {
            color: #7dd3fc !important;
            text-decoration: underline !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def make_sparkline(values: list, color: str, fill_rgba: str) -> go.Figure:
    fig = go.Figure()
    if not values:
        values = [0, 0]
    fig.add_trace(
        go.Scatter(
            y=values,
            mode="lines",
            line=dict(color=color, width=2),
            fill="tozeroy",
            fillcolor=fill_rgba,
            hoverinfo="skip",
        )
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=2, b=0),
        height=38,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        showlegend=False,
    )
    return fig


def make_security_donut(score: int) -> go.Figure:
    color = "#22c55e" if score >= 80 else ("#f59e0b" if score >= 50 else "#ef4444")
    fig = go.Figure(
        data=[
            go.Pie(
                values=[score, max(0, 100 - score)],
                hole=0.74,
                marker=dict(colors=[color, "rgba(148,163,184,0.16)"]),
                textinfo="none",
                hoverinfo="skip",
                sort=False,
            )
        ]
    )
    fig.update_layout(
        margin=dict(l=4, r=4, t=4, b=4),
        height=145,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        annotations=[
            dict(
                text=f"<b>{score}%</b><br><span style='font-size:10px;color:#94a3b8'>Security Score</span>",
                x=0.5,
                y=0.5,
                font=dict(size=20, color="#f8fafc"),
                showarrow=False,
            )
        ],
    )
    return fig


def compute_dashboard_metrics(trusted_df: pd.DataFrame, incident_df: pd.DataFrame) -> dict:
    if trusted_df.empty:
        return {
            "motor_health": 98.7,
            "health_delta": "+0.2%",
            "security_status": "Secure",
            "security_score": 100,
            "threats": 0,
            "avg_temp": 36.4,
            "temp_delta": "-0.3 °C",
            "power_kw": 2.8,
            "power_delta": "-1.1%",
            "motor_id": "motor01-node01",
            "model": "SIM-1.0.0",
            "operating_mode": "Normal",
            "sync_time": "21:45:32",
            "ttf_hours": "> 720 hours",
            "uptime": "0d 0h 15m",
        }

    df = trusted_df.copy()
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest

    # Motor health based on telemetry_trust and residual
    if "telemetry_trust" in df.columns and df["telemetry_trust"].notna().any():
        trust_mean = float(df["telemetry_trust"].tail(20).mean())
        residual = abs(float(latest.get("temperature_residual_c", 0.0) or 0.0))
        motor_health = max(0.0, min(100.0, round(trust_mean * 100.0 - min(residual * 0.4, 15.0), 1)))
    else:
        motor_health = 98.7

    prev_trust = float(prev.get("telemetry_trust", 1.0) or 1.0) * 100.0
    health_diff = round(motor_health - prev_trust, 1)
    health_delta = f"{'+' if health_diff >= 0 else ''}{health_diff}%"

    # Security status & score
    total = len(df)
    trusted_cnt = int((df.get("validation_status", pd.Series()) == "TRUSTED").sum())
    attacks = int(df.get("classification", pd.Series()).isin(["CYBER_TELEMETRY_ATTACK_LIKELY"]).sum())
    anomalies = int(df.get("physical_risk", pd.Series()).isin(["HIGH"]).sum())
    rejected_incidents = 0
    if not incident_df.empty and "validation_status" in incident_df.columns:
        rejected_incidents = int((incident_df["validation_status"] == "REJECTED").sum())

    if attacks > 0:
        security_status = "Alert"
        security_score = max(15, int(round((trusted_cnt / max(1, total)) * 100)) - attacks * 5)
    elif anomalies > 0:
        security_status = "Warning"
        security_score = max(40, int(round((trusted_cnt / max(1, total)) * 100)) - anomalies * 3)
    else:
        security_status = "Secure"
        security_score = int(round((trusted_cnt / max(1, total)) * 100)) if total else 100

    # Temperature
    avg_temp = round(float(df["temp_c"].tail(20).mean()), 1) if "temp_c" in df.columns else 36.4
    temp_diff = round(float(latest.get("temp_c", avg_temp)) - float(prev.get("temp_c", avg_temp)), 1)
    temp_delta = f"{'+' if temp_diff >= 0 else ''}{temp_diff} °C"

    # Estimated power consumption (3-phase motor approximation from current_rms_a)
    if "current_rms_a" in df.columns and df["current_rms_a"].notna().any():
        cur_latest = float(latest["current_rms_a"])
        cur_prev = float(prev["current_rms_a"])
        # Scaled industrial motor power in kW (400V 3-phase * pf 0.85 * sqrt(3) / 1000)
        power_kw = round(max(0.1, cur_latest * 0.59), 2)
        prev_kw = max(0.1, cur_prev * 0.59)
        p_diff = round(((power_kw - prev_kw) / prev_kw) * 100, 1)
        power_delta = f"{'+' if p_diff >= 0 else ''}{p_diff}%"
    else:
        power_kw = 2.8
        power_delta = "-1.1%"

    # Sync time & uptime
    ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce").dropna()
    if not ts.empty:
        sync_time = ts.iloc[-1].strftime("%H:%M:%S")
        span = ts.iloc[-1] - ts.iloc[0]
        days = span.days
        hours, rem = divmod(span.seconds, 3600)
        mins, _ = divmod(rem, 60)
        uptime = f"{days}d {hours}h {mins}m"
    else:
        sync_time = "--:--:--"
        uptime = "0d 0h 0m"

    # Operating mode
    cls_val = str(latest.get("classification", "NORMAL"))
    operating_mode = "Normal" if cls_val == "NORMAL" else cls_val.replace("_", " ").title()

    # Estimated Time to Failure
    if motor_health >= 90:
        ttf_hours = "> 720 hours"
    elif motor_health >= 70:
        ttf_hours = "~ 168 hours"
    else:
        ttf_hours = "< 48 hours"

    return {
        "motor_health": motor_health,
        "health_delta": health_delta,
        "security_status": security_status,
        "security_score": security_score,
        "threats": attacks,
        "rejected_incidents": rejected_incidents,
        "anomalies": anomalies,
        "avg_temp": avg_temp,
        "temp_delta": temp_delta,
        "power_kw": power_kw,
        "power_delta": power_delta,
        "motor_id": str(latest.get("device_id", "motor01-node01")),
        "model": "SIM-1.0.0",
        "operating_mode": operating_mode,
        "sync_time": sync_time,
        "ttf_hours": ttf_hours,
        "uptime": uptime,
    }
