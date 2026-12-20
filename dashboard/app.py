from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st

from theme import compute_dashboard_metrics, inject_custom_css

st.set_page_config(
    page_title="TrustTwin-Guard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

# Session state defaults
if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"
if "data_file" not in st.session_state:
    st.session_state.data_file = "data/trusted/pipeline_decisions.csv"
if "health_threshold" not in st.session_state:
    st.session_state.health_threshold = 65
if "live_sync" not in st.session_state:
    st.session_state.live_sync = True
if "metric_range" not in st.session_state:
    st.session_state.metric_range = "1h"


@st.cache_data(show_spinner=False, ttl=15)
def load_trusted_data(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    for col in [
        "seq",
        "temp_c",
        "current_rms_a",
        "vib_rms_g",
        "predicted_temp_c",
        "temperature_residual_c",
        "telemetry_trust",
    ]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@st.cache_data(show_spinner=False, ttl=15)
def load_incident_data() -> pd.DataFrame:
    inc_dir = Path("data/incidents")
    if not inc_dir.is_dir():
        return pd.DataFrame()
    files = sorted(inc_dir.glob("*.csv"))
    dfs = []
    for f in files:
        try:
            part = pd.read_csv(f)
            part["source_file"] = f.name
            dfs.append(part)
        except Exception:
            continue
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()


trusted_df = load_trusted_data(st.session_state.data_file)
incident_df = load_incident_data()
metrics = compute_dashboard_metrics(trusted_df, incident_df)

# Sidebar Navigation
NAV_ITEMS = [
    ("Dashboard", "🏠"),
    ("Digital Twin", "🧊"),
    ("Security Monitor", "🛡️"),
    ("Predictive Analytics", "📊"),
    ("Incident Logs", "📋"),
    ("System Settings", "⚙️"),
    ("About", "ℹ️"),
]

with st.sidebar:
    st.markdown(
        """
        <div class="tt-brand">
            <div class="tt-brand-icon">🛡️</div>
            <div>
                <div class="tt-brand-title">TrustTwin-Guard</div>
                <div class="tt-brand-sub">Secure. Predict. Respond.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for label, icon in NAV_ITEMS:
        is_active = st.session_state.active_page == label
        if st.button(
            f"{icon}  {label}",
            key=f"nav_{label}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_page = label
            st.rerun()

    status_dot = "tt-dot-green" if metrics["security_status"] == "Secure" else "tt-dot-red"
    status_text = "All Systems Online" if metrics["security_status"] == "Secure" else f"Status: {metrics['security_status']}"
    status_color = "#22c55e" if metrics["security_status"] == "Secure" else "#f87171"

    st.markdown(
        f"""
        <div class="tt-sys-status">
            <div class="tt-sys-row">
                <span class="{status_dot}"></span>
                <span>System Status</span>
            </div>
            <div class="tt-sys-online" style="color:{status_color};">{status_text}</div>
            <div class="tt-sys-uptime">Uptime: {metrics['uptime']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Top Header Bar
now_str = datetime.now().strftime("%b %d, %Y  %H:%M:%S")
live_dot = "🟢 Live" if st.session_state.live_sync else "🟡 Paused"
st.markdown(
    f"""
    <div class="tt-header">
        <div>
            <div class="tt-header-title">TrustTwin-Guard</div>
            <div class="tt-header-sub">A Low-Cost Trust-Aware Digital Twin for Secure Predictive Maintenance</div>
        </div>
        <div class="tt-header-right">
            <span class="tt-live-pill">{live_dot}</span>
            <span style="color:#64748b;">|</span>
            <span>📅 {now_str}</span>
            <span class="tt-avatar">SK</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Page Dispatch
page = st.session_state.active_page

if page == "Dashboard":
    from pages.overview import render_page
    render_page(trusted_df, incident_df, metrics)
elif page == "Digital Twin":
    from pages.digital_twin import render_page
    render_page(trusted_df, metrics)
elif page == "Security Monitor":
    from pages.security_monitor import render_page
    render_page(trusted_df, incident_df, metrics)
elif page == "Predictive Analytics":
    from pages.predictive_analytics import render_page
    render_page(trusted_df, metrics)
elif page == "Incident Logs":
    from pages.incident_logs import render_page
    render_page(trusted_df, incident_df)
elif page == "System Settings":
    from pages.settings import render_page
    render_page()
elif page == "About":
    from pages.about import render_page
    render_page()
