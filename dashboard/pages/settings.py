from pathlib import Path
import streamlit as st


def render_page():
    st.markdown("### ⚙️ System Settings")

    trusted_dir = Path("data/trusted")
    available_files = sorted([str(p).replace("\\", "/") for p in trusted_dir.glob("*.csv")]) if trusted_dir.is_dir() else []
    if not available_files:
        available_files = ["data/trusted/pipeline_decisions.csv"]

    with st.container(border=True):
        st.markdown('<div class="tt-card-title">Telemetry & Pipeline Configuration</div>', unsafe_allow_html=True)

        current_idx = available_files.index(st.session_state.data_file) if st.session_state.data_file in available_files else 0
        selected_file = st.selectbox("Active Telemetry Dataset", options=available_files, index=current_idx)
        threshold = st.slider("Predictive Maintenance Health Threshold (%)", min_value=20, max_value=95, value=int(st.session_state.health_threshold))
        live_sync = st.toggle("Live Sync Indicator", value=bool(st.session_state.live_sync))

        col1, col2 = st.columns([1, 1])
        if col1.button("Save Settings", type="primary", use_container_width=True):
            st.session_state.data_file = selected_file
            st.session_state.health_threshold = threshold
            st.session_state.live_sync = live_sync
            st.cache_data.clear()
            st.success("Settings saved and telemetry cache refreshed.")
            st.rerun()

        if col2.button("Reload Telemetry Data", use_container_width=True):
            st.cache_data.clear()
            st.success("Cache cleared and data reloaded.")
            st.rerun()
