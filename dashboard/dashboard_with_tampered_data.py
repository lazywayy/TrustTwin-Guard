import streamlit as st
import pandas as pd
import plotly.express as px
import os
from pathlib import Path

# Paths to data files
TRUSTED_TELEMETRY_PATH = "data/trusted/pipeline_decisions.csv"
TAMPERED_TELEMETRY_PATH = "data/trusted/tampered_sensor_decisions.csv"

# Load the pipeline decisions
try:
    df = pd.read_csv(TRUSTED_TELEMETRY_PATH)
except FileNotFoundError:
    st.error("Pipeline decisions file not found. Run the pipeline first.")
    st.stop()

# Load tampered data
try:
    tampered_df = pd.read_csv(TAMPERED_TELEMETRY_PATH)
except FileNotFoundError:
    st.warning("Tampered sensor data not found. Skipping tampered data visualization.")

# Streamlit App Title
st.title("TrustTwin-Guard Dashboard with Tampered Data")

# Sidebar for Controls
st.sidebar.header("Dashboard Controls")

# Filter by sequence number (for testing)
sequence_filter = st.sidebar.number_input(
    "Filter by sequence number",
    min_value=0,
    max_value=len(df),
    value=0,
    step=1,
)

# Filter data based on sequence
filtered_df = df[df["seq"].between(sequence_filter, sequence_filter + 10)]

# Telemetry Visualization
st.header("Telemetry Data")

# Plot temperature over time
if not filtered_df.empty:
    fig_temp = px.line(
        filtered_df,
        x="seq",
        y="temp_c",
        title="Motor Temperature Over Time",
        labels={"seq": "Sequence Number", "temp_c": "Temperature (°C)"},
    )
    st.plotly_chart(fig_temp)

    # Plot current over time
    fig_current = px.line(
        filtered_df,
        x="seq",
        y="current_rms_a",
        title="Motor Current Over Time",
        labels={"seq": "Sequence Number", "current_rms_a": "Current (A)"},
    )
    st.plotly_chart(fig_current)

# Tampered Data Visualization
if not tampered_df.empty:
    st.header("Tampered Sensor Data")

    # Plot tampered temperature
    tampered_temp = px.line(
        tampered_df,
        x="seq",
        y="temp_c",
        title="Tampered Temperature Over Time",
        labels={"seq": "Sequence Number", "temp_c": "Temperature (°C)"},
    )
    st.plotly_chart(tampered_temp)

# Trust and Risk Metrics
st.header("Trust and Risk Metrics")

# Trust score distribution
if not filtered_df.empty:
    trust_scores = filtered_df["telemetry_trust"].dropna()
    fig_trust = px.histogram(
        trust_scores,
        nbins=10,
        title="Telemetry Trust Score Distribution",
        labels={"y": "Count", "x": "Trust Score"},
    )
    st.plotly_chart(fig_trust)

# Physical risk distribution
if not filtered_df.empty:
    risk_dist = filtered_df["physical_risk"].value_counts()
    fig_risk = px.pie(
        risk_dist,
        values=risk_dist.values,
        names=risk_dist.index,
        title="Physical Risk Distribution",
    )
    st.plotly_chart(fig_risk)

# Decision Logs
st.header("Decision Logs")

# Display decision details
if not filtered_df.empty:
    st.dataframe(
        filtered_df[[
            "seq", "temp_c", "current_rms_a", "vib_rms_g",
            "validation_status", "validation_reason",
            "telemetry_trust", "classification", "action",
            "physical_risk"
        ]],
        hide_index=True,
    )

# Tampered Decision Logs
if not tampered_df.empty:
    st.subheader("Tampered Sensor Decisions")
    st.dataframe(
        tampered_df[[
            "seq", "temp_c", "current_rms_a", "vib_rms_g",
            "validation_status", "validation_reason",
            "telemetry_trust", "classification", "action",
            "physical_risk"
        ]],
        hide_index=True,
    )

# Summary
st.header("Summary")
st.write("### System Status")
st.write(f"- Trusted records processed: {len(df)}")

# Example: Check if any records were classified as attacks
attack_records = df[df["classification"] == "CYBER_TELEMETRY_ATTACK_LIKELY"]
st.write(f"### Attack Classification")
st.write(f"- Attack records detected: {len(attack_records)}")

# Tampered records
st.write(f"### Tampered Sensor Detection")
st.write(f"- Tampered records detected: {len(tampered_df)}")