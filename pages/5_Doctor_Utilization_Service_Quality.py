
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Doctor Utilisation & Service Quality | Apollo",
    page_icon="🏥",
    layout="wide"
)


# ==================================================
# DASHBOARD STYLING
# ==================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F4F7FB;
    }

    [data-testid="stSidebar"] {
        background-color: #EDF3F9;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E1E8F0;
        padding: 18px 16px;
        border-radius: 16px;
        box-shadow: 0 5px 15px rgba(16, 59, 112, 0.06);
        min-height: 115px;
    }

    [data-testid="stMetricLabel"] {
        color: #65758B;
        font-size: 14px;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #173B63;
        font-size: 26px;
        font-weight: 700;
    }

    div[data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E1E8F0;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# PLOTLY CONFIGURATION
# ==================================================

CHART_CONFIG = {
    "displayModeBar": False,
    "displaylogo": False
}


def format_chart(fig, height=480):

    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(
            family="Arial",
            size=13,
            color="#526477"
        ),
        title=dict(
            font=dict(
                size=18,
                color="#173B63"
            ),
            x=0.02,
            xanchor="left"
        ),
        margin=dict(
            l=65,
            r=55,
            t=75,
            b=70
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_size=13,
            font_color="#173B63"
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E8EDF3",
        zeroline=False,
        automargin=True
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E8EDF3",
        zeroline=False,
        automargin=True
    )

    return fig


# ==================================================
# LOAD DATA
# ==================================================

@st.cache_data
def load_data():

    data_folder = (
        Path(__file__).resolve().parents[1] / "Data"
    )

    appointments = pd.read_csv(
        data_folder / "apollo_appointments_fact.csv"
    )

    doctors = pd.read_csv(
        data_folder / "apollo_doctors_dim.csv"
    )

    return appointments, doctors


appointments, doctors = load_data()


# ==================================================
# FILTER VALID APPOINTMENTS
# ==================================================

valid_appointments = appointments[
    appointments["appointment_status"].isin(
        ["Completed", "No-Show", "Cancelled"]
    )
].copy()


completed_data = valid_appointments[
    valid_appointments["appointment_status"] == "Completed"
].copy()


# ==================================================
# DATA TYPE CONVERSION
# ==================================================

numeric_columns = [
    "doctor_utilization_pct",
    "wait_time_minutes",
    "consultation_duration_min",
    "patient_satisfaction_score",
    "actual_fee_charged"
]

for column in numeric_columns:

    completed_data[column] = pd.to_numeric(
        completed_data[column],
        errors="coerce"
    )


doctors["experience_years"] = pd.to_numeric(
    doctors["experience_years"],
    errors="coerce"
)


# ==================================================
# SIDEBAR FILTERS
# ==================================================

st.sidebar.header("Service Quality Filters")

completed_data["appointment_date"] = pd.to_datetime(
    completed_data["appointment_date"],
    errors="coerce"
)

completed_data["Year"] = (
    completed_data["appointment_date"].dt.year
)

available_years = sorted(
    completed_data["Year"].dropna().unique().tolist()
)

selected_years = st.sidebar.multiselect(
    "Select Year",
    options=available_years,
    default=available_years
)

filtered_data = completed_data[
    completed_data["Year"].isin(selected_years)
].copy()


if filtered_data.empty:

    st.warning(
        "No completed appointments for the selected year."
    )

    st.stop()


# ==================================================
# DASHBOARD HEADER
# ==================================================

st.title("Doctor Utilisation & Service Quality")

st.caption(
    "Doctor workload, patient waiting time, consultation "
    "experience and doctor experience analysis"
)

st.divider()


# ==================================================
# KPI METRICS
# ==================================================

total_completed = len(filtered_data)

average_utilization = (
    filtered_data["doctor_utilization_pct"].mean()
)

average_wait = (
    filtered_data["wait_time_minutes"].mean()
)

average_duration = (
    filtered_data["consultation_duration_min"].mean()
)


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Completed Visits",
    f"{total_completed:,}"
)

col2.metric(
    "Avg. Doctor Utilisation",
    f"{average_utilization:.2f}%"
)

col3.metric(
    "Avg. Waiting Time",
    f"{average_wait:.2f} min"
)

col4.metric(
    "Avg. Consultation",
    f"{average_duration:.2f} min"
)

st.divider()


# ==================================================
# Q1: DOCTOR UTILISATION BY SPECIALTY
# ==================================================

st.header("1. Doctor Utilisation by Specialty")


doctor_utilization = filtered_data.groupby(
    "specialty"
).agg(
    Doctor_Count=("doctor_id", "nunique"),
    Average_Utilization=("doctor_utilization_pct", "mean"),
    Minimum_Utilization=("doctor_utilization_pct", "min"),
    Maximum_Utilization=("doctor_utilization_pct", "max")
).round(2).reset_index()


doctor_utilization = doctor_utilization.sort_values(
    "Average_Utilization",
    ascending=True
)


fig = px.bar(
    doctor_utilization,
    x="Average_Utilization",
    y="specialty",
    orientation="h",
    text_auto=".2f",
    color_discrete_sequence=["#3979B9"],
    title="Average Doctor Utilisation by Specialty",
    labels={
        "Average_Utilization": "Average Utilisation (%)",
        "specialty": "Specialty"
    }
)


fig.update_traces(
    textposition="outside",
    cliponaxis=False,
    marker_line_width=0
)


fig.update_layout(
    xaxis_title="Average Utilisation (%)",
    yaxis_title="Specialty",
    xaxis=dict(
        range=[0, 85]
    ),
    margin=dict(
        l=170,
        r=65,
        t=75,
        b=65
    )
)


fig = format_chart(fig, height=530)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


with st.expander("View Specialty Utilisation Details"):

    st.dataframe(
        doctor_utilization,
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ==================================================
# Q2: PATIENT WAITING TIME ANALYSIS
# ==================================================

st.header("2. Patient Waiting Time Analysis")


# --------------------------------------------------
# Specialty-wise Waiting Time
# --------------------------------------------------

specialty_wait = filtered_data.groupby(
    "specialty"
).agg(
    Total_Appointments=("wait_time_minutes", "count"),
    Average_Wait=("wait_time_minutes", "mean"),
    Median_Wait=("wait_time_minutes", "median"),
    Maximum_Wait=("wait_time_minutes", "max")
).round(2).reset_index()


# --------------------------------------------------
# Time of Day Waiting Time
# Keep raw averages before plotting.
# --------------------------------------------------

time_wait = filtered_data.groupby(
    "time_of_day"
).agg(
    Total_Appointments=("wait_time_minutes", "count"),
    Average_Wait=("wait_time_minutes", "mean"),
    Median_Wait=("wait_time_minutes", "median")
).reset_index()


time_order = [
    "Morning",
    "Afternoon",
    "Evening"
]

time_wait["time_of_day"] = pd.Categorical(
    time_wait["time_of_day"],
    categories=time_order,
    ordered=True
)

time_wait = time_wait.sort_values(
    "time_of_day"
)


col1, col2 = st.columns(2, gap="large")


# --------------------------------------------------
# Specialty Chart
# --------------------------------------------------

with col1:

    fig = px.bar(
        specialty_wait.sort_values("Average_Wait"),
        x="Average_Wait",
        y="specialty",
        orientation="h",
        text_auto=".2f",
        color="Average_Wait",
        color_continuous_scale=[
            "#DCEAF7",
            "#6CA6D9",
            "#2166A5",
            "#103B70"
        ],
        title="Average Waiting Time by Specialty",
        labels={
            "Average_Wait": "Average Waiting Time (Minutes)",
            "specialty": "Specialty"
        }
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        xaxis_title="Average Waiting Time (Minutes)",
        yaxis_title="Specialty",
        coloraxis_showscale=False,
        xaxis=dict(
            range=[
                0,
                specialty_wait["Average_Wait"].max() * 1.18
            ]
        ),
        margin=dict(
            l=145,
            r=45,
            t=75,
            b=65
        )
    )

    fig = format_chart(fig, height=530)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


# --------------------------------------------------
# Time of Day Bar Chart
# --------------------------------------------------

with col2:

    fig = px.bar(
        time_wait,
        x="time_of_day",
        y="Average_Wait",
        text="Average_Wait",
        title="Average Waiting Time by Time of Day",
        labels={
            "time_of_day": "Time of Day",
            "Average_Wait": "Average Waiting Time (Minutes)"
        },
        color_discrete_sequence=["#2166A5"]
    )

    fig.update_traces(
        texttemplate="%{text:.2f} min",
        textposition="outside",
        textfont=dict(
            size=12,
            color="#17365D"
        ),
        marker_line_color="#12395D",
        marker_line_width=1,
        cliponaxis=False
    )

    maximum_wait = time_wait["Average_Wait"].max()

    fig.update_layout(
        xaxis_title="Time of Day",
        yaxis_title="Average Waiting Time (Minutes)",
        yaxis=dict(
            range=[
                0,
                maximum_wait * 1.15
            ],
            dtick=2
        ),
        showlegend=False,
        margin=dict(
            l=65,
            r=35,
            t=75,
            b=65
        )
    )

    fig = format_chart(fig, height=530)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


st.caption(
    "Average waiting times are nearly identical across Morning, "
    "Afternoon and Evening. The zero-based Y-axis preserves "
    "an accurate visual comparison."
)


with st.expander("View Waiting Time Details"):

    st.subheader("Specialty-wise Waiting Time")

    st.dataframe(
        specialty_wait,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Time of Day Waiting Time")

    time_wait_display = time_wait.copy()

    time_wait_display["Average_Wait"] = (
        time_wait_display["Average_Wait"].round(3)
    )

    time_wait_display["Median_Wait"] = (
        time_wait_display["Median_Wait"].round(3)
    )

    st.dataframe(
        time_wait_display,
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ==================================================
# Q3: CONSULTATION DURATION VS SATISFACTION
# ==================================================

st.header("3. Consultation Duration vs Patient Satisfaction")


satisfaction_data = filtered_data.dropna(
    subset=[
        "consultation_duration_min",
        "patient_satisfaction_score"
    ]
).copy()


correlation = satisfaction_data[
    [
        "consultation_duration_min",
        "patient_satisfaction_score"
    ]
].corr().iloc[0, 1]


col1, col2 = st.columns(2, gap="large")


with col1:

    st.metric(
        "Pearson Correlation",
        f"{correlation:.3f}"
    )

    if abs(correlation) < 0.1:

        st.info(
            "There is practically no linear relationship "
            "between consultation duration and satisfaction."
        )

    elif correlation > 0:

        st.info(
            "A positive linear relationship is observed."
        )

    else:

        st.info(
            "A negative linear relationship is observed."
        )


with col2:

    st.metric(
        "Average Satisfaction Score",
        f"{satisfaction_data['patient_satisfaction_score'].mean():.2f} / 5"
    )

    st.metric(
        "Average Consultation Duration",
        f"{satisfaction_data['consultation_duration_min'].mean():.2f} min"
    )


fig = px.scatter(
    satisfaction_data,
    x="consultation_duration_min",
    y="patient_satisfaction_score",
    opacity=0.08,
    title="Consultation Duration vs Patient Satisfaction",
    labels={
        "consultation_duration_min": "Consultation Duration (Minutes)",
        "patient_satisfaction_score": "Patient Satisfaction Score"
    },
    trendline="ols"
)


fig.update_traces(
    marker=dict(
        size=7
    ),
    selector=dict(mode="markers")
)


fig.update_layout(
    xaxis_title="Consultation Duration (Minutes)",
    yaxis_title="Patient Satisfaction Score",
    yaxis=dict(
        range=[0.8, 5.2]
    ),
    margin=dict(
        l=70,
        r=45,
        t=75,
        b=65
    )
)


fig = format_chart(fig, height=520)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


st.caption(
    "Correlation measures linear association, not causation."
)


st.divider()


# ==================================================
# Q4: DOCTOR EXPERIENCE VS CONSULTATION FEE
# ==================================================

st.header("4. Doctor Experience vs Consultation Fee")


# --------------------------------------------------
# Merge Doctor Experience
# --------------------------------------------------

experience_data = filtered_data.merge(
    doctors[
        [
            "doctor_id",
            "experience_years"
        ]
    ],
    on="doctor_id",
    how="left",
    validate="many_to_one"
)


experience_data = experience_data.dropna(
    subset=[
        "experience_years",
        "actual_fee_charged"
    ]
).copy()


# --------------------------------------------------
# Experience Groups
# --------------------------------------------------

experience_data["Experience Group"] = pd.cut(
    experience_data["experience_years"],
    bins=[
        -1,
        5,
        10,
        20,
        float("inf")
    ],
    labels=[
        "0-5 Years",
        "6-10 Years",
        "11-20 Years",
        "Above 20 Years"
    ]
)


# --------------------------------------------------
# Experience Summary
# --------------------------------------------------

experience_summary = experience_data.groupby(
    "Experience Group",
    observed=True
).agg(
    Total_Appointments=("appointment_id", "count"),
    Average_Experience=("experience_years", "mean"),
    Average_Fee=("actual_fee_charged", "mean"),
    Median_Fee=("actual_fee_charged", "median")
).round(2).reset_index()


col1, col2 = st.columns(2, gap="large")


# --------------------------------------------------
# Boxplot: Fee Distribution
# --------------------------------------------------

with col1:

    fig = px.box(
        experience_data,
        x="Experience Group",
        y="actual_fee_charged",
        color="Experience Group",
        category_orders={
            "Experience Group": [
                "0-5 Years",
                "6-10 Years",
                "11-20 Years",
                "Above 20 Years"
            ]
        },
        title="Fee Distribution by Experience",
        points=False,
        color_discrete_sequence=[
            "#2166A5",
            "#6CA6D9",
            "#367DB5",
            "#103B70"
        ],
        labels={
            "Experience Group": "Doctor Experience",
            "actual_fee_charged": "Actual Fee Charged (₹)"
        }
    )

    fig.update_layout(
        xaxis_title="Doctor Experience (Years)",
        yaxis_title="Actual Fee Charged (₹)",
        showlegend=False,
        margin=dict(
            l=75,
            r=25,
            t=85,
            b=85
        )
    )

    fig.update_xaxes(
        tickmode="array",
        tickvals=[
            "0-5 Years",
            "6-10 Years",
            "11-20 Years",
            "Above 20 Years"
        ],
        ticktext=[
            "0-5",
            "6-10",
            "11-20",
            "20+"
        ],
        tickangle=0,
        tickfont=dict(size=11)
    )

    fig = format_chart(fig, height=530)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


# --------------------------------------------------
# Scatterplot: Experience vs Fee
# --------------------------------------------------

with col2:

    experience_correlation = experience_data[
        [
            "experience_years",
            "actual_fee_charged"
        ]
    ].corr().iloc[0, 1]

    st.metric(
        "Experience vs Fee Correlation",
        f"{experience_correlation:.3f}"
    )

    fig = px.scatter(
        experience_data,
        x="experience_years",
        y="actual_fee_charged",
        opacity=0.08,
        trendline="ols",
        title="Doctor Experience vs Actual Fee Charged",
        labels={
            "experience_years": "Doctor Experience (Years)",
            "actual_fee_charged": "Actual Fee Charged (₹)"
        }
    )

    fig.update_traces(
        marker=dict(
            size=7
        ),
        selector=dict(mode="markers")
    )

    fig.update_layout(
        xaxis_title="Doctor Experience (Years)",
        yaxis_title="Actual Fee Charged (₹)",
        margin=dict(
            l=75,
            r=35,
            t=75,
            b=65
        )
    )

    fig = format_chart(fig, height=530)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


# --------------------------------------------------
# Doctor Experience Details
# --------------------------------------------------

with st.expander("View Doctor Experience and Fee Details"):

    st.subheader("Experience Group Summary")

    st.dataframe(
        experience_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Appointment-level Details")

    st.dataframe(
        experience_data[
            [
                "doctor_id",
                "experience_years",
                "specialty",
                "actual_fee_charged"
            ]
        ].head(100),
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Apollo Hospital | Doctor Utilisation & Service Quality Dashboard"
)
