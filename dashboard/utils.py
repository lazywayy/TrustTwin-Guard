import pandas as pd
from pathlib import Path
import streamlit as st

@st.cache_data(show_spinner=False)
def load_trusted() -> pd.DataFrame:
    path = Path('data/trusted/pipeline_decisions.csv')
    if not path.exists():
        st.warning('Trusted telemetry file not found.')
        return pd.DataFrame()
    df = pd.read_csv(path)
    # type conversion
    for col in ['seq', 'temp_c', 'current_rms_a', 'vib_rms_g', 'predicted_temp_c', 'temperature_residual_c', 'telemetry_trust']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True, errors='coerce')
    return df

@st.cache_data(show_spinner=False)
def load_incidents() -> pd.DataFrame:
    # concatenate all incident csvs if multiple exist
    incident_dir = Path('data/incidents')
    if not incident_dir.is_dir():
        return pd.DataFrame()
    files = list(incident_dir.glob('*.csv'))
    dfs = []
    for f in files:
        try:
            dfs.append(pd.read_csv(f))
        except Exception:
            continue
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()

@st.cache_data(show_spinner=False)
def load_raw() -> pd.DataFrame:
    raw_dir = Path('data/raw')
    files = list(raw_dir.glob('*.csv'))
    dfs = []
    for f in files:
        try:
            dfs.append(pd.read_csv(f))
        except Exception:
            continue
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()
