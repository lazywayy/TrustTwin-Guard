import pandas as pd
import streamlit as st


def render_page(trusted_df: pd.DataFrame, incident_df: pd.DataFrame):
    st.markdown("### 📋 Incident Logs & Audit Trail")

    tab1, tab2 = st.tabs(["Security Incidents", "Pipeline Decisions"])

    with tab1:
        if incident_df.empty:
            st.info("No incident logs found in data/incidents/.")
        else:
            c1, c2 = st.columns(2)
            sources = sorted(incident_df["source_file"].dropna().unique().tolist()) if "source_file" in incident_df.columns else []
            sel_src = c1.multiselect("Incident Dataset", options=sources, default=sources)
            statuses = sorted(incident_df["validation_status"].dropna().unique().tolist()) if "validation_status" in incident_df.columns else []
            sel_status = c2.multiselect("Validation Status", options=statuses, default=statuses)

            df_view = incident_df.copy()
            if sel_src and "source_file" in df_view.columns:
                df_view = df_view[df_view["source_file"].isin(sel_src)]
            if sel_status and "validation_status" in df_view.columns:
                df_view = df_view[df_view["validation_status"].isin(sel_status)]

            st.dataframe(df_view, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Filtered Incidents (CSV)",
                data=df_view.to_csv(index=False).encode("utf-8"),
                file_name="filtered_incidents.csv",
                mime="text/csv",
            )

    with tab2:
        if trusted_df.empty:
            st.info("No pipeline decision records available.")
        else:
            only_alerts = st.checkbox("Show only non-NORMAL / flagged records", value=False)
            dec_view = trusted_df.copy()
            if only_alerts and "classification" in dec_view.columns:
                dec_view = dec_view[dec_view["classification"] != "NORMAL"]
            st.dataframe(dec_view.sort_values("timestamp", ascending=False), use_container_width=True, hide_index=True)
