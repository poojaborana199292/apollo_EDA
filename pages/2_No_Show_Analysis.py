
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="No-Show Analysis | Apollo Hospital",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# COMMON DASHBOARD STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F4F7FB;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    h1 {
        color: #17365D;
        font-weight: 700;
    }

    h2 {
        color: #243B53;
        font-weight: 650;
    }

    h3, h4 {
        color: #334E68;
        font-weight: 600;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E3EAF2;
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 3px 10px rgba(20, 50, 80, 0.05);
    }

    [data-testid="stMetricLabel"] {
        color: #52606D;
        font-size: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #17365D;
        font-weight: 700;
    }

    [data-testid="stSidebar"] {
        background-color: #EAF0FA;
    }

    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE4ED;
        border-radius: 10px;
    }

    hr {
        border-color: #DCE4ED;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# PLOTLY CONFIGURATION
# --------------------------------------------------

CHART_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False,
    "responsive": True
}

CHART_TEMPLATE = "plotly_white"

NAVY = "#103B70"
BLUE = "#367DB5"
LIGHT_BLUE = "#DCEAF7"

COLOR_SCALE = [
    "#DCEAF7",
    "#A9C9E3",
    "#6F9FC7",
    "#367DB5",
    "#103B70"
]


# --------------------------------------------------
# COMMON CHART FORMATTING FUNCTION
# --------------------------------------------------

def format_chart(
    fig,
    horizontal=False,
    x_max=None,
    y_max=None,
    height=420
):

    fig.update_layout(
        template=CHART_TEMPLATE,
        height=height,
        font=dict(
            family="Arial",
            size=13,
            color="#52606D"
        ),
        title_font=dict(
            size=17,
            color="#243B53"
        ),
        title_x=0.02,
        margin=dict(
            l=25,
            r=100,
            t=65,
            b=45
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        showlegend=False,
        coloraxis_showscale=False
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E9EEF5",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=False,
        zeroline=False
    )

    if horizontal and x_max is not None and x_max > 0:
        fig.update_xaxes(
            range=[0, x_max * 1.22]
        )

    if not horizontal and y_max is not None and y_max > 0:
        fig.update_yaxes(
            range=[0, y_max * 1.20]
        )

    fig.update_traces(
        cliponaxis=False
    )

    return fig


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():

    file_path = (
        Path(__file__).resolve().parents[1]
        / "Data"
        / "apollo_appointments_fact.csv"
    )

    return pd.read_csv(file_path)


try:
    appointments = load_data()

except FileNotFoundError:
    st.error("Apollo appointments fact dataset not found.")
    st.stop()

except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()


# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

appointments["appointment_date"] = pd.to_datetime(
    appointments["appointment_date"],
    errors="coerce"
)

valid_appointments = appointments[
    appointments["appointment_status"].isin(
        ["Completed", "No-Show", "Cancelled"]
    )
].copy()

valid_appointments["Year"] = (
    valid_appointments["appointment_date"].dt.year
)


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Analysis Filters")

available_years = sorted(
    valid_appointments["Year"].dropna().unique().tolist()
)

selected_years = st.sidebar.multiselect(
    "Select Year",
    options=available_years,
    default=available_years
)

filtered_data = valid_appointments[
    valid_appointments["Year"].isin(selected_years)
].copy()


if filtered_data.empty:
    st.warning("No appointment records available for the selected year.")
    st.stop()


# --------------------------------------------------
# NO-SHOW RATE FUNCTION
# --------------------------------------------------

def calculate_no_show_rate(data, column):

    summary = pd.crosstab(
        data[column],
        data["appointment_status"]
    )

    summary = summary.reindex(
        columns=["Completed", "No-Show", "Cancelled"],
        fill_value=0
    )

    denominator = summary[
        ["Completed", "No-Show", "Cancelled"]
    ].sum(axis=1)

    summary["No-Show Rate"] = (
        summary["No-Show"]
        .div(denominator.where(denominator.ne(0)))
        .mul(100)
    )

    summary["Total Appointments"] = denominator

    return summary.sort_values(
        "No-Show Rate",
        ascending=False
    )


# --------------------------------------------------
# PAGE HEADING
# --------------------------------------------------

st.title("No-Show Analysis")

st.caption(
    "Patient attendance behaviour, booking patterns "
    "and appointment dropout risk"
)


# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

total_appointments = len(filtered_data)

no_show_count = (
    filtered_data["appointment_status"] == "No-Show"
).sum()

cancelled_count = (
    filtered_data["appointment_status"] == "Cancelled"
).sum()

completed_count = (
    filtered_data["appointment_status"] == "Completed"
).sum()

no_show_rate = (
    no_show_count / total_appointments * 100
    if total_appointments > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Appointments",
    f"{total_appointments:,}"
)

col2.metric(
    "No-Show Count",
    f"{no_show_count:,}"
)

col3.metric(
    "No-Show Rate",
    f"{no_show_rate:.2f}%"
)

col4.metric(
    "Completed",
    f"{completed_count:,}"
)

st.divider()


# --------------------------------------------------
# Q1: SPECIALTY AND CITY NO-SHOW RATES
# --------------------------------------------------

st.header("1. No-Show Rates by Specialty and City")

col1, col2 = st.columns(2)

with col1:

    specialty_summary = calculate_no_show_rate(
        filtered_data,
        "specialty"
    ).reset_index()

    fig = px.bar(
        specialty_summary,
        x="No-Show Rate",
        y="specialty",
        orientation="h",
        title="No-Show Rate by Specialty",
        text="No-Show Rate",
        color="No-Show Rate",
        color_continuous_scale=COLOR_SCALE
    )

    fig.update_traces(
        texttemplate="%{x:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="No-Show Rate (%)",
        yaxis_title="Specialty",
        yaxis={"categoryorder": "total ascending"}
    )

    fig = format_chart(
        fig,
        horizontal=True,
        x_max=specialty_summary["No-Show Rate"].max(),
        height=540
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


with col2:

    city_summary = calculate_no_show_rate(
        filtered_data,
        "city"
    ).reset_index()

    fig = px.bar(
        city_summary,
        x="No-Show Rate",
        y="city",
        orientation="h",
        title="No-Show Rate by City",
        text="No-Show Rate",
        color="No-Show Rate",
        color_continuous_scale=COLOR_SCALE
    )

    fig.update_traces(
        texttemplate="%{x:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="No-Show Rate (%)",
        yaxis_title="City",
        yaxis={"categoryorder": "total ascending"}
    )

    fig = format_chart(
        fig,
        horizontal=True,
        x_max=city_summary["No-Show Rate"].max(),
        height=540
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


st.divider()


# --------------------------------------------------
# Q2: BOOKING LEAD TIME
# --------------------------------------------------

st.header("2. Booking Lead Time vs No-Show Rate")

filtered_data["booking_lead_days"] = pd.to_numeric(
    filtered_data["booking_lead_days"],
    errors="coerce"
)

filtered_data["Lead Time Group"] = pd.cut(
    filtered_data["booking_lead_days"],
    bins=[-1, 0, 7, 14, 30, float("inf")],
    labels=[
        "Same Day",
        "1-7 Days",
        "8-14 Days",
        "15-30 Days",
        "31+ Days"
    ]
)

lead_order = [
    "Same Day",
    "1-7 Days",
    "8-14 Days",
    "15-30 Days",
    "31+ Days"
]

lead_summary = calculate_no_show_rate(
    filtered_data.dropna(subset=["Lead Time Group"]),
    "Lead Time Group"
).reindex(lead_order).dropna(
    subset=["No-Show Rate"]
).reset_index()

fig = px.bar(
    lead_summary,
    x="Lead Time Group",
    y="No-Show Rate",
    title="No-Show Rate by Booking Lead Time",
    text="No-Show Rate",
    color="No-Show Rate",
    color_continuous_scale=COLOR_SCALE,
    category_orders={"Lead Time Group": lead_order}
)

fig.update_traces(
    texttemplate="%{y:.2f}%",
    textposition="outside"
)

fig.update_layout(
    xaxis_title="Booking Lead Time",
    yaxis_title="No-Show Rate (%)"
)

fig = format_chart(
    fig,
    y_max=lead_summary["No-Show Rate"].max(),
    height=430
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


st.divider()


# --------------------------------------------------
# Q3: TIME OF DAY AND WEEKEND ANALYSIS
# --------------------------------------------------

st.header("3. Time of Day and Day Type Analysis")

col1, col2 = st.columns(2)

with col1:

    time_summary = calculate_no_show_rate(
        filtered_data,
        "time_of_day"
    ).reset_index()

    time_order = [
        "Morning",
        "Afternoon",
        "Evening"
    ]

    time_summary["time_of_day"] = pd.Categorical(
        time_summary["time_of_day"],
        categories=time_order,
        ordered=True
    )

    time_summary = time_summary.sort_values(
        "time_of_day"
    )

    fig = px.line(
        time_summary,
        x="time_of_day",
        y="No-Show Rate",
        markers=True,
        title="No-Show Rate by Time of Day"
    )

    fig.update_traces(
        mode="lines+markers+text",
        line=dict(
            color=BLUE,
            width=3
        ),
        marker=dict(
            size=10,
            color=NAVY
        ),
        texttemplate="%{y:.2f}%",
        textposition="top center"
    )

    fig.update_layout(
        xaxis_title="Time of Day",
        yaxis_title="No-Show Rate (%)"
    )

    fig = format_chart(
        fig,
        y_max=time_summary["No-Show Rate"].max(),
        height=430
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


with col2:

    filtered_data["Day Type"] = (
        filtered_data["appointment_day_of_week"]
        .apply(
            lambda x: "Weekend"
            if x in [5, 6]
            else "Weekday"
        )
    )

    day_summary = calculate_no_show_rate(
        filtered_data,
        "Day Type"
    ).reindex(
        ["Weekend", "Weekday"]
    ).dropna(
        subset=["No-Show Rate"]
    ).reset_index()

    fig = px.bar(
        day_summary,
        x="Day Type",
        y="No-Show Rate",
        title="Weekday vs Weekend No-Show Rate",
        text="No-Show Rate",
        color="Day Type",
        color_discrete_map={
            "Weekend": "#E6A23C",
            "Weekday": BLUE
        }
    )

    fig.update_traces(
        texttemplate="%{y:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Day Type",
        yaxis_title="No-Show Rate (%)"
    )

    fig = format_chart(
        fig,
        y_max=day_summary["No-Show Rate"].max(),
        height=430
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


st.divider()


# --------------------------------------------------
# Q4: APPOINTMENT TYPE AND BOOKING CHANNEL
# --------------------------------------------------

st.header("4. Appointment Type and Booking Channel Risk")

col1, col2 = st.columns(2)

with col1:

    type_summary = calculate_no_show_rate(
        filtered_data,
        "appointment_type"
    ).reset_index()

    fig = px.bar(
        type_summary,
        x="No-Show Rate",
        y="appointment_type",
        orientation="h",
        title="No-Show Rate by Appointment Type",
        text="No-Show Rate",
        color="No-Show Rate",
        color_continuous_scale=COLOR_SCALE
    )

    fig.update_traces(
        texttemplate="%{x:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="No-Show Rate (%)",
        yaxis_title="Appointment Type",
        yaxis={"categoryorder": "total ascending"}
    )

    fig = format_chart(
        fig,
        horizontal=True,
        x_max=type_summary["No-Show Rate"].max(),
        height=430
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


with col2:

    channel_summary = calculate_no_show_rate(
        filtered_data,
        "booking_channel"
    ).reset_index()

    fig = px.bar(
        channel_summary,
        x="No-Show Rate",
        y="booking_channel",
        orientation="h",
        title="No-Show Rate by Booking Channel",
        text="No-Show Rate",
        color="No-Show Rate",
        color_continuous_scale=COLOR_SCALE
    )

    fig.update_traces(
        texttemplate="%{x:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="No-Show Rate (%)",
        yaxis_title="Booking Channel",
        yaxis={"categoryorder": "total ascending"}
    )

    fig = format_chart(
        fig,
        horizontal=True,
        x_max=channel_summary["No-Show Rate"].max(),
        height=430
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


# --------------------------------------------------
# DETAILED ANALYSIS DATA
# --------------------------------------------------

st.divider()

with st.expander("View Detailed No-Show Analysis Data"):

    st.subheader("Specialty Analysis")

    st.dataframe(
        specialty_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("City Analysis")

    st.dataframe(
        city_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Booking Lead Time Analysis")

    st.dataframe(
        lead_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Appointment Type Analysis")

    st.dataframe(
        type_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Booking Channel Analysis")

    st.dataframe(
        channel_summary,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Apollo Hospital Analytics | No-Show Analysis"
)
