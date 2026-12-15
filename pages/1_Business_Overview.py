
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Business Overview | Apollo Hospital",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# PROFESSIONAL DASHBOARD STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>

    /* Main application background */
    .stApp {
        background-color: #F5F7FB;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
    }

    /* Main title */
    h1 {
        color: #17365D;
        font-weight: 700;
    }

    h2, h3 {
        color: #24476A;
        font-weight: 600;
    }

    /* Subtitle */
    .page-subtitle {
        color: #64748B;
        font-size: 15px;
        margin-bottom: 20px;
    }

    /* KPI cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px 16px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 14px;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #17365D;
        font-size: 28px;
        font-weight: 700;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #EAF0F8;
    }

    /* Expanders */
    div[data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
    }

    /* Dividers */
    hr {
        border-color: #DCE4EF;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("Business Overview")

st.markdown(
    """
    <div class="page-subtitle">
        Appointment trends, outcomes and booking channel performance
    </div>
    """,
    unsafe_allow_html=True
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "Data"
    / "apollo_appointments_cleaned.csv"
)


@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    df["appointment_date"] = pd.to_datetime(
        df["appointment_date"],
        errors="coerce"
    )

    return df


try:
    df = load_data()

except Exception as error:
    st.error(f"Unable to load appointment data: {error}")
    st.stop()


# --------------------------------------------------
# SIDEBAR FILTER
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

st.sidebar.markdown("### Appointment Year")

df = df.dropna(
    subset=["appointment_date"]
).copy()

df["appointment_year"] = (
    df["appointment_date"].dt.year
)

available_years = sorted(
    df["appointment_year"].dropna().unique()
)

selected_years = st.sidebar.multiselect(
    "Select Year",
    options=available_years,
    default=available_years
)

if not selected_years:

    st.warning("Please select at least one year.")

    st.stop()


filtered_df = df[
    df["appointment_year"].isin(selected_years)
].copy()


# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

st.subheader("Hospital Performance Indicators")

total_appointments = len(filtered_df)

completed = (
    filtered_df["appointment_status"] == "Completed"
).sum()

no_show = (
    filtered_df["appointment_status"] == "No-Show"
).sum()

cancelled = (
    filtered_df["appointment_status"] == "Cancelled"
).sum()

scheduled = (
    filtered_df["appointment_status"] == "Scheduled"
).sum()


col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Appointments",
    f"{total_appointments:,}"
)

col2.metric(
    "Completed",
    f"{completed:,}"
)

col3.metric(
    "No-Show",
    f"{no_show:,}"
)

col4.metric(
    "Cancelled",
    f"{cancelled:,}"
)

col5.metric(
    "Scheduled",
    f"{scheduled:,}"
)

st.divider()


# --------------------------------------------------
# COMMON PLOTLY THEME
# --------------------------------------------------

chart_template = "plotly_white"

chart_config = {
    "displayModeBar": False,
    "responsive": True
}


# --------------------------------------------------
# MONTHLY APPOINTMENT TREND
# --------------------------------------------------

st.subheader("Monthly Appointment Volume")

monthly_data = (
    filtered_df
    .groupby(
        filtered_df["appointment_date"].dt.to_period("M")
    )
    .size()
    .reset_index(name="Total Appointments")
)

monthly_data["Month"] = (
    monthly_data["appointment_date"].dt.to_timestamp()
)


fig_monthly = px.line(
    monthly_data,
    x="Month",
    y="Total Appointments",
    markers=True,
    title="Monthly Appointment Trend",
    template=chart_template,
    color_discrete_sequence=["#2374AB"]
)

fig_monthly.update_traces(
    line=dict(width=3),
    marker=dict(size=8),
    hovertemplate=(
        "<b>%{x|%B %Y}</b><br>"
        "Appointments: %{y:,}"
        "<extra></extra>"
    )
)

fig_monthly.update_layout(
    xaxis_title="Month",
    yaxis_title="Total Appointments",
    title_x=0.02,
    title_font_size=17,
    hovermode="x unified",
    margin=dict(l=20, r=20, t=60, b=20),
    yaxis=dict(
        rangemode="tozero",
        showgrid=True,
        gridcolor="#E9EEF5"
    ),
    xaxis=dict(
        showgrid=False
    )
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True,
    config=chart_config
)


# --------------------------------------------------
# QUARTERLY APPOINTMENT TREND
# --------------------------------------------------

st.subheader("Quarterly Appointment Volume")

quarterly_data = (
    filtered_df
    .groupby(
        filtered_df["appointment_date"].dt.to_period("Q")
    )
    .size()
    .reset_index(name="Total Appointments")
)

quarterly_data["Quarter"] = (
    quarterly_data["appointment_date"].astype(str)
)


fig_quarterly = px.bar(
    quarterly_data,
    x="Quarter",
    y="Total Appointments",
    title="Quarterly Appointment Trend",
    text="Total Appointments",
    template=chart_template,
    color_discrete_sequence=["#3B82A0"]
)

fig_quarterly.update_traces(
    texttemplate="%{text:,}",
    textposition="outside",
    hovertemplate=(
        "<b>%{x}</b><br>"
        "Appointments: %{y:,}"
        "<extra></extra>"
    )
)

fig_quarterly.update_layout(
    xaxis_title="Quarter",
    yaxis_title="Total Appointments",
    title_x=0.02,
    title_font_size=17,
    margin=dict(l=20, r=20, t=60, b=20),
    showlegend=False,
    yaxis=dict(
        rangemode="tozero",
        showgrid=True,
        gridcolor="#E9EEF5"
    )
)

st.plotly_chart(
    fig_quarterly,
    use_container_width=True,
    config=chart_config
)

st.divider()


# --------------------------------------------------
# APPOINTMENT OUTCOME DISTRIBUTION
# --------------------------------------------------

st.subheader("Appointment Outcome & Booking Channel")

col1, col2 = st.columns(2, gap="large")


with col1:

    st.markdown("#### Appointment Outcome Distribution")

    outcome_data = (
        filtered_df["appointment_status"]
        .value_counts()
        .rename_axis("Appointment Status")
        .reset_index(name="Appointments")
    )

    status_colors = {
        "Completed": "#21976B",
        "No-Show": "#E05252",
        "Cancelled": "#E9A23B",
        "Scheduled": "#4C84C5"
    }

    fig_outcome = px.pie(
        outcome_data,
        names="Appointment Status",
        values="Appointments",
        hole=0.55,
        title="Appointment Status Split",
        template=chart_template,
        color="Appointment Status",
        color_discrete_map=status_colors
    )

    fig_outcome.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hole=0.55,
        marker=dict(
            line=dict(
                color="#FFFFFF",
                width=2
            )
        ),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Appointments: %{value:,}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        )
    )

    fig_outcome.update_layout(
        title_x=0.02,
        title_font_size=16,
        legend_title="Appointment Status",
        margin=dict(l=10, r=10, t=60, b=20)
    )

    st.plotly_chart(
        fig_outcome,
        use_container_width=True,
        config=chart_config
    )


# --------------------------------------------------
# BOOKING CHANNEL ANALYSIS
# --------------------------------------------------

with col2:

    st.markdown("#### Booking Channel Performance")

    channel_data = (
        filtered_df["booking_channel"]
        .fillna("Unknown")
        .value_counts()
        .rename_axis("Booking Channel")
        .reset_index(name="Appointments")
        .sort_values(
            "Appointments",
            ascending=True
        )
    )

    fig_channel = px.bar(
        channel_data,
        x="Appointments",
        y="Booking Channel",
        orientation="h",
        text="Appointments",
        title="Appointments by Booking Channel",
        template=chart_template,
        color_discrete_sequence=["#4779B8"]
    )

    fig_channel.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Appointments: %{x:,}"
            "<extra></extra>"
        )
    )

    fig_channel.update_layout(
    xaxis_title="Total Appointments",
    yaxis_title="Booking Channel",
    title_x=0.02,
    title_font_size=16,
    margin=dict(l=10, r=80, t=60, b=20),
    showlegend=False,
    xaxis=dict(
        range=[
            0,
            channel_data["Appointments"].max() * 1.30
        ],
        showgrid=True,
        gridcolor="#E9EEF5"
    )
)
    st.plotly_chart(
        fig_channel,
        use_container_width=True,
        config=chart_config
    )


# --------------------------------------------------
# DETAILED DATA TABLES
# --------------------------------------------------

st.divider()

st.subheader("Detailed Appointment Data")

with st.expander("Monthly Appointment Data"):

    monthly_display = monthly_data[
        ["Month", "Total Appointments"]
    ].copy()

    monthly_display["Month"] = (
        monthly_display["Month"].dt.strftime("%B %Y")
    )

    st.dataframe(
        monthly_display,
        use_container_width=True,
        hide_index=True
    )


with st.expander("Booking Channel Data"):

    st.dataframe(
        channel_data.sort_values(
            "Appointments",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Apollo Hospital Analytics | Business Overview"
)
