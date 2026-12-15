
from pathlib import Path

import pandas as pd
import streamlit as st

# --------------------------------------------------
# Page configuration
# --------------------------------------------------
st.set_page_config(
    page_title="Apollo Hospital Analytics",
    page_icon="🏥",
    layout="wide"
)

# --------------------------------------------------
# Load appointment data
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "Data" / "apollo_appointments_cleaned.csv"


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


try:
    appointments = load_data()
except FileNotFoundError:
    st.error(f"Dataset not found: {DATA_PATH}")
    st.stop()
except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()

# --------------------------------------------------
# Main dashboard
# --------------------------------------------------
st.title("Apollo Hospital Analytics Dashboard")

st.markdown(
    """
    Welcome to the Apollo Hospital Analytics Platform.

    Explore appointment trends, no-show behaviour,
    patient engagement, financial performance,
    and doctor service quality.
    """
)

st.divider()

# --------------------------------------------------
# Overall KPIs
# --------------------------------------------------
total_appointments = len(appointments)

status_counts = (
    appointments["appointment_status"]
    .value_counts()
)

completed = int(status_counts.get("Completed", 0))
no_show = int(status_counts.get("No-Show", 0))
cancelled = int(status_counts.get("Cancelled", 0))
scheduled = int(status_counts.get("Scheduled", 0))

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Appointments", f"{total_appointments:,}")
col2.metric("Completed", f"{completed:,}")
col3.metric("No-Show", f"{no_show:,}")
col4.metric("Cancelled", f"{cancelled:,}")
col5.metric("Scheduled", f"{scheduled:,}")

st.divider()

# --------------------------------------------------
# Dataset information
# --------------------------------------------------
st.subheader("Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Columns", len(appointments.columns))
col2.metric("Unique Patients", appointments["patient_id"].nunique())
col3.metric("Unique Doctors", appointments["doctor_id"].nunique())

st.subheader("Appointment Data Preview")

st.dataframe(
    appointments.head(10),
    use_container_width=True
)

st.caption(
    "Use the dashboard pages in the sidebar to explore "
    "the six analytical sections."
)
