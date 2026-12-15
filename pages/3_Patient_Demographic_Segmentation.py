
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Patient Demographic Segmentation | Apollo Hospital",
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

COLOR_SCALE = [
    "#DCEAF7",
    "#A9C9E3",
    "#6F9FC7",
    "#367DB5",
    "#103B70"
]


# --------------------------------------------------
# COMMON CHART FORMATTING
# --------------------------------------------------

def format_chart(
    fig,
    horizontal=False,
    x_max=None,
    y_max=None,
    height=430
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
        showlegend=False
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

appointments["patient_age"] = pd.to_numeric(
    appointments["patient_age"],
    errors="coerce"
)


# --------------------------------------------------
# VALID APPOINTMENT RECORDS
# Scheduled appointments excluded
# --------------------------------------------------

valid_appointments = appointments[
    appointments["appointment_status"].isin(
        ["Completed", "No-Show", "Cancelled"]
    )
].copy()


# --------------------------------------------------
# HELPER FUNCTION: NO-SHOW RATE
# --------------------------------------------------

def calculate_no_show_rate(data, group_column):

    summary = data.groupby(
        group_column,
        dropna=False
    ).agg(
        Total_Appointments=("appointment_status", "size"),

        No_Show_Count=(
            "appointment_status",
            lambda x: (x == "No-Show").sum()
        ),

        Completed_Count=(
            "appointment_status",
            lambda x: (x == "Completed").sum()
        ),

        Cancelled_Count=(
            "appointment_status",
            lambda x: (x == "Cancelled").sum()
        )
    )

    summary["No-Show Rate"] = (
        summary["No_Show_Count"]
        / summary["Total_Appointments"]
        * 100
    )

    return summary.reset_index()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Patient Demographic Filters")

valid_appointments["Year"] = (
    valid_appointments["appointment_date"].dt.year
)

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

    st.warning(
        "No appointment records available for the selected year."
    )

    st.stop()


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("Patient Demographic Segmentation")

st.caption(
    "Patient age, gender, chronic conditions and "
    "appointment attendance patterns"
)


# --------------------------------------------------
# OVERALL PATIENT KPIs
# --------------------------------------------------

total_appointments = len(filtered_data)

completed = (
    filtered_data["appointment_status"] == "Completed"
).sum()

no_show = (
    filtered_data["appointment_status"] == "No-Show"
).sum()

cancelled = (
    filtered_data["appointment_status"] == "Cancelled"
).sum()

no_show_rate = (
    no_show / total_appointments * 100
    if total_appointments > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Appointments",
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
    "No-Show Rate",
    f"{no_show_rate:.2f}%"
)

st.divider()


# ==================================================
# Q1: AGE, GENDER AND CHRONIC CONDITION ANALYSIS
# ==================================================

st.header("1. Patient Demographic Analysis")

st.caption(
    "Understanding how age, gender and chronic conditions "
    "are associated with appointment no-shows"
)


# --------------------------------------------------
# AGE GROUP ANALYSIS
# --------------------------------------------------

age_order = [
    "Child",
    "Teen",
    "Young Adult",
    "Adult",
    "Middle-aged",
    "Senior"
]

age_summary = calculate_no_show_rate(
    filtered_data.dropna(subset=["age_group"]),
    "age_group"
)

age_summary["age_group"] = (
    age_summary["age_group"]
    .astype(str)
    .str.strip()
)

age_summary["_sort_order"] = (
    age_summary["age_group"].map(
        {
            value: index
            for index, value in enumerate(age_order)
        }
    )
)

age_summary = (
    age_summary
    .sort_values("_sort_order")
    .drop(columns="_sort_order")
    .reset_index(drop=True)
)


# --------------------------------------------------
# GENDER ANALYSIS
# --------------------------------------------------

gender_summary = calculate_no_show_rate(
    filtered_data,
    "patient_gender"
)


# --------------------------------------------------
# CHRONIC CONDITION ANALYSIS
# --------------------------------------------------

chronic_summary = calculate_no_show_rate(
    filtered_data,
    "patient_chronic_condition"
)


# --------------------------------------------------
# AGE GROUP AND GENDER CHARTS
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:

    if age_summary.empty:

        st.warning(
            "No valid age-group records available."
        )

    else:

        fig = px.bar(
            age_summary,
            x="age_group",
            y="No-Show Rate",
            title="No-Show Rate by Age Group",
            text="No-Show Rate",
            color="No-Show Rate",
            color_continuous_scale=COLOR_SCALE,
            category_orders={
                "age_group": age_order
            }
        )

        fig.update_traces(
            texttemplate="%{y:.2f}%",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            xaxis_title="Age Group",
            yaxis_title="No-Show Rate (%)",
            coloraxis_showscale=False,
            uniformtext_minsize=10,
            uniformtext_mode="hide"
        )

        fig = format_chart(
            fig,
            y_max=age_summary["No-Show Rate"].max(),
            height=430
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config=CHART_CONFIG
        )


with col2:

    fig = px.bar(
        gender_summary,
        x="patient_gender",
        y="No-Show Rate",
        title="No-Show Rate by Gender",
        text="No-Show Rate",
        color="No-Show Rate",
        color_continuous_scale=COLOR_SCALE
    )

    fig.update_traces(
        texttemplate="%{y:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Gender",
        yaxis_title="No-Show Rate (%)",
        coloraxis_showscale=False
    )

    fig = format_chart(
        fig,
        y_max=gender_summary["No-Show Rate"].max(),
        height=430
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


# --------------------------------------------------
# CHRONIC CONDITION CHART
# --------------------------------------------------

chronic_plot_data = chronic_summary.sort_values(
    "No-Show Rate",
    ascending=True
)

fig = px.bar(
    chronic_plot_data,
    x="No-Show Rate",
    y="patient_chronic_condition",
    orientation="h",
    title="No-Show Rate by Chronic Condition",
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
    yaxis_title="Chronic Condition",
    coloraxis_showscale=False
)

fig = format_chart(
    fig,
    horizontal=True,
    x_max=chronic_plot_data["No-Show Rate"].max(),
    height=430
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


# --------------------------------------------------
# DETAILED DEMOGRAPHIC DATA
# --------------------------------------------------

with st.expander("View Detailed Demographic Analysis Data"):

    st.subheader("Age Group Analysis")

    st.dataframe(
        age_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Gender Analysis")

    st.dataframe(
        gender_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Chronic Condition Analysis")

    st.dataframe(
        chronic_summary,
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ==================================================
# Q2: VISIT REASON AND DROPOUT ANALYSIS
# ==================================================

st.header("2. Visit Reason and Patient Dropout Analysis")

st.caption(
    "Identifying common visit reasons and appointment "
    "dropout patterns"
)


# --------------------------------------------------
# VISIT REASON FREQUENCY
# --------------------------------------------------

visit_reason_summary = filtered_data.groupby(
    "visit_reason",
    dropna=False
).agg(
    Total_Appointments=("appointment_status", "size")
).reset_index()

visit_reason_summary = visit_reason_summary.sort_values(
    "Total_Appointments",
    ascending=True
)


# --------------------------------------------------
# VISIT REASON OUTCOME ANALYSIS
# --------------------------------------------------

visit_outcomes = pd.crosstab(
    filtered_data["visit_reason"],
    filtered_data["appointment_status"]
)

for status in ["Completed", "No-Show", "Cancelled"]:

    if status not in visit_outcomes.columns:
        visit_outcomes[status] = 0


visit_outcomes = visit_outcomes[
    ["Completed", "No-Show", "Cancelled"]
]

visit_rates = (
    visit_outcomes.div(
        visit_outcomes.sum(axis=1),
        axis=0
    ) * 100
)

visit_rates["Dropout Rate"] = (
    visit_rates["No-Show"]
    + visit_rates["Cancelled"]
)

visit_rates = visit_rates.sort_values(
    "Dropout Rate",
    ascending=False
)


# --------------------------------------------------
# VISIT REASON FREQUENCY CHART
# --------------------------------------------------

visit_reason_plot = visit_reason_summary.sort_values(
    "Total_Appointments",
    ascending=True
)

fig = px.bar(
    visit_reason_plot,
    x="Total_Appointments",
    y="visit_reason",
    orientation="h",
    title="Appointment Count by Visit Reason",
    text="Total_Appointments",
    color="Total_Appointments",
    color_continuous_scale=COLOR_SCALE
)

fig.update_traces(
    texttemplate="%{x:,}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    template=CHART_TEMPLATE,
    height=620,
    title_x=0.02,
    title_font=dict(
        size=18,
        color="#243B53"
    ),
    font=dict(
        family="Arial",
        size=13,
        color="#52606D"
    ),
    xaxis_title="Total Appointments",
    yaxis_title="Visit Reason",
    coloraxis_showscale=False,
    margin=dict(
        l=180,
        r=100,
        t=70,
        b=55
    ),
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF"
)

fig.update_xaxes(
    showgrid=True,
    gridcolor="#E9EEF5",
    zeroline=False,
    range=[
        0,
        visit_reason_plot["Total_Appointments"].max() * 1.18
    ]
)

fig.update_yaxes(
    showgrid=False,
    automargin=True,
    tickfont=dict(size=12)
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


# --------------------------------------------------
# VISIT REASON OUTCOME HEATMAP
# --------------------------------------------------

heatmap_data = visit_rates[
    ["No-Show", "Cancelled", "Dropout Rate"]
]

fig = px.imshow(
    heatmap_data,
    text_auto=".2f",
    aspect="auto",
    color_continuous_scale=COLOR_SCALE,
    title="Visit Reason vs Appointment Outcome Rates",
    labels={
        "x": "Appointment Outcome",
        "y": "Visit Reason",
        "color": "Rate (%)"
    }
)

fig.update_traces(
    texttemplate="%{z:.2f}%",
    textfont=dict(size=12)
)

fig.update_layout(
    template=CHART_TEMPLATE,
    height=620,
    title_x=0.02,
    title_font=dict(
        size=18,
        color="#243B53"
    ),
    font=dict(
        family="Arial",
        size=13,
        color="#52606D"
    ),
    margin=dict(
        l=180,
        r=90,
        t=70,
        b=65
    ),
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    coloraxis_colorbar=dict(
        title="Rate (%)",
        thickness=15,
        len=0.85
    )
)

fig.update_xaxes(
    side="bottom",
    tickfont=dict(size=12),
    showgrid=False
)

fig.update_yaxes(
    automargin=True,
    tickfont=dict(size=12),
    showgrid=False
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


# --------------------------------------------------
# DETAILED VISIT REASON DATA
# --------------------------------------------------

with st.expander("View Detailed Visit Reason Analysis Data"):

    st.subheader("Visit Reason Appointment Counts")

    st.dataframe(
        visit_reason_summary,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Visit Reason Outcome Rates (%)")

    st.dataframe(
        visit_rates.round(2),
        use_container_width=True
    )


st.divider()


# ==================================================
# Q3: AGE DISTRIBUTION BY SPECIALTY
# ==================================================

st.header("3. Patient Age Distribution by Specialty")

st.caption(
    "Comparing patient age distributions across Paediatrics, "
    "Gynaecology and Psychiatry"
)


# --------------------------------------------------
# FILTER SELECTED SPECIALTIES
# --------------------------------------------------

selected_specialties = [
    "Paediatrics",
    "Gynaecology",
    "Psychiatry"
]

specialty_age_data = filtered_data[
    filtered_data["specialty"].isin(
        selected_specialties
    )
].copy()

specialty_age_data = specialty_age_data.dropna(
    subset=["patient_age"]
)


# --------------------------------------------------
# AGE STATISTICS
# --------------------------------------------------

age_statistics = specialty_age_data.groupby(
    "specialty"
).agg(
    Total_Patients=("patient_age", "count"),
    Average_Age=("patient_age", "mean"),
    Median_Age=("patient_age", "median"),
    Minimum_Age=("patient_age", "min"),
    Maximum_Age=("patient_age", "max")
).round(2)


# --------------------------------------------------
# UNDER-18 PATIENT ANALYSIS
# --------------------------------------------------

under_18_data = specialty_age_data[
    specialty_age_data["patient_age"] < 18
]

under_18_summary = under_18_data.groupby(
    "specialty"
).size().reset_index(
    name="Under_18_Patients"
)

total_specialty_patients = (
    specialty_age_data.groupby("specialty")
    .size()
    .reset_index(name="Total_Patients")
)

under_18_summary = total_specialty_patients.merge(
    under_18_summary,
    on="specialty",
    how="left"
)

under_18_summary["Under_18_Patients"] = (
    under_18_summary["Under_18_Patients"].fillna(0)
)

under_18_summary["Under_18_Percentage"] = (
    under_18_summary["Under_18_Patients"]
    / under_18_summary["Total_Patients"]
    * 100
).round(2)


# --------------------------------------------------
# AGE DISTRIBUTION BOXPLOT
# --------------------------------------------------

if specialty_age_data.empty:

    st.warning(
        "No records found for the selected specialties "
        "in the selected year."
    )

else:

    fig = px.box(
        specialty_age_data,
        x="specialty",
        y="patient_age",
        color="specialty",
        category_orders={
            "specialty": selected_specialties
        },
        points="outliers",
        title="Patient Age Distribution Across Specialties",
        color_discrete_sequence=[
            NAVY,
            BLUE,
            "#8DB5D8"
        ]
    )

    fig.update_layout(
        template=CHART_TEMPLATE,
        height=480,
        title_x=0.02,
        title_font=dict(
            size=17,
            color="#243B53"
        ),
        font=dict(
            family="Arial",
            size=13,
            color="#52606D"
        ),
        xaxis_title="Specialty",
        yaxis_title="Patient Age (Years)",
        showlegend=False,
        margin=dict(
            l=25,
            r=35,
            t=65,
            b=45
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF"
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E9EEF5",
        zeroline=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CHART_CONFIG
    )


# --------------------------------------------------
# SPECIALTY AGE STATISTICS
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("Age Distribution Statistics")

    st.dataframe(
        age_statistics,
        use_container_width=True
    )


with col2:

    st.subheader("Patients Below 18 Years")

    st.dataframe(
        under_18_summary,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# DATA QUALITY OBSERVATION
# --------------------------------------------------

st.info(
    "Data Quality Check: Patients below 18 years appearing "
    "in Gynaecology or Psychiatry should be reviewed against "
    "the source records. These records should not be removed "
    "without validation."
)


st.divider()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Apollo Hospital Analytics | Patient Demographic Segmentation"
)
