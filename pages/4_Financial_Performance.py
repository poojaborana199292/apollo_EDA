
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Financial Performance | Apollo Hospital",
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

def format_chart(fig, height=430):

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
            l=35,
            r=45,
            t=65,
            b=50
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


# --------------------------------------------------
# VALID APPOINTMENT RECORDS
# --------------------------------------------------

valid_appointments = appointments[
    appointments["appointment_status"].isin(
        ["Completed", "No-Show", "Cancelled"]
    )
].copy()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Financial Performance Filters")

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
        "No records available for the selected year."
    )

    st.stop()


# --------------------------------------------------
# COMPLETED APPOINTMENTS
# Revenue analysis only on Completed appointments
# --------------------------------------------------

completed_data = filtered_data[
    filtered_data["appointment_status"] == "Completed"
].copy()


if completed_data.empty:

    st.warning(
        "No completed appointments available for the selected year."
    )

    st.stop()


# --------------------------------------------------
# NUMERIC CONVERSION
# --------------------------------------------------

numeric_columns = [
    "consultation_fee",
    "actual_fee_charged",
    "revenue_realized",
    "insurance_covered_amount",
    "patient_out_of_pocket"
]

for column in numeric_columns:

    if column in filtered_data.columns:

        filtered_data[column] = pd.to_numeric(
            filtered_data[column],
            errors="coerce"
        )

        completed_data[column] = pd.to_numeric(
            completed_data[column],
            errors="coerce"
        )


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("Financial Performance Dashboard")

st.caption(
    "Revenue performance, specialty profitability indicators, "
    "city revenue and insurance coverage analysis"
)


# --------------------------------------------------
# OVERALL FINANCIAL KPIs
# --------------------------------------------------


# --------------------------------------------------
# KPI Calculations
# --------------------------------------------------

total_revenue = completed_data["revenue_realized"].sum()

total_completed = len(completed_data)

average_revenue = (
    total_revenue / total_completed
    if total_completed > 0
    else 0
)

total_no_show = (
    filtered_data["appointment_status"] == "No-Show"
).sum()


# --------------------------------------------------
# KPI Card Styling
# --------------------------------------------------

st.markdown("""
<style>

.kpi-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 18px;
    padding: 24px 20px;
    min-height: 135px;
    box-shadow: 0 4px 12px rgba(31, 65, 100, 0.06);
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 14px;
}

.kpi-label {
    color: #64748B;
    font-size: 16px;
    font-weight: 500;
    line-height: 1.4;
    min-height: 22px;
    overflow-wrap: break-word;
}

.kpi-value {
    color: #17365D;
    font-size: clamp(21px, 1.8vw, 32px);
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
    letter-spacing: -0.5px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# KPI Display
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4, gap="medium")

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Realized Revenue</div>
        <div class="kpi-value">₹{total_revenue / 10000000:.2f} Cr</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Completed Appointments</div>
        <div class="kpi-value">{total_completed:,}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Average Revenue / Visit</div>
        <div class="kpi-value">₹{average_revenue:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">No-Show Appointments</div>
        <div class="kpi-value">{total_no_show:,}</div>
    </div>
    """, unsafe_allow_html=True)


st.divider()


# ==================================================
# Q1: REVENUE OPPORTUNITY FROM NO-SHOWS
# ==================================================

st.header("1. Revenue Opportunity from No-Shows")

st.caption(
    "Estimating potential revenue opportunity associated "
    "with appointments that resulted in No-Show"
)


# --------------------------------------------------
# REVENUE BY APPOINTMENT STATUS
# --------------------------------------------------

status_summary = filtered_data.groupby(
    "appointment_status"
).agg(
    Total_Appointments=("appointment_status", "size"),
    Consultation_Fee=("consultation_fee", "sum"),
    Revenue_Realized=("revenue_realized", "sum")
).reset_index()


# --------------------------------------------------
# ESTIMATED NO-SHOW REVENUE OPPORTUNITY
# --------------------------------------------------

completed_revenue = completed_data["revenue_realized"].sum()

completed_count = len(completed_data)

no_show_count = (
    filtered_data["appointment_status"] == "No-Show"
).sum()

average_completed_revenue = (
    completed_revenue / completed_count
    if completed_count > 0
    else 0
)

estimated_no_show_revenue = (
    no_show_count * average_completed_revenue
)


# --------------------------------------------------
# Q1 KPIs
# --------------------------------------------------

col1, col2 = st.columns(2)

col1.metric(
    "Realized Revenue",
    f"₹{completed_revenue:,.0f}"
)

col2.metric(
    "Estimated No-Show Revenue Opportunity",
    f"₹{estimated_no_show_revenue:,.0f}"
)


# --------------------------------------------------
# REVENUE COMPARISON CHART
# --------------------------------------------------

revenue_comparison = pd.DataFrame({
    "Revenue Category": [
        "Realized Revenue",
        "Estimated No-Show Opportunity"
    ],
    "Revenue": [
        completed_revenue,
        estimated_no_show_revenue
    ]
})

fig = px.bar(
    revenue_comparison,
    x="Revenue Category",
    y="Revenue",
    text="Revenue",
    color="Revenue Category",
    color_discrete_sequence=[
        NAVY,
        "#8DB5D8"
    ],
    title="Realized Revenue vs Estimated No-Show Opportunity"
)

fig.update_traces(
    texttemplate="₹%{y:,.0f}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    xaxis_title="Revenue Category",
    yaxis_title="Revenue (₹)",
    showlegend=False,
    uniformtext_minsize=11,
    uniformtext_mode="hide"
)

fig.update_yaxes(
    tickformat=",.0f",
    range=[
        0,
        max(
            revenue_comparison["Revenue"].max() * 1.20,
            1
        )
    ]
)

fig = format_chart(
    fig,
    height=460
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


st.info(
    "Estimated opportunity assumes that No-Show appointments "
    "could have generated the same average revenue as completed "
    "appointments. This is an estimate, not confirmed revenue loss."
)


with st.expander("View Detailed Revenue by Appointment Status"):

    st.dataframe(
        status_summary,
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ==================================================
# Q2: REVENUE BY SPECIALTY AND APPOINTMENT TYPE
# ==================================================

st.header("2. Revenue by Specialty and Appointment Type")

st.caption(
    "Comparing average realized revenue across medical "
    "specialties and appointment types"
)


# --------------------------------------------------
# SPECIALTY AND APPOINTMENT TYPE PIVOT
# --------------------------------------------------

revenue_specialty_type = completed_data.pivot_table(
    index="specialty",
    columns="appointment_type",
    values="revenue_realized",
    aggfunc="mean"
).round(2)


# --------------------------------------------------
# HEATMAP
# --------------------------------------------------

if revenue_specialty_type.empty:

    st.warning(
        "No specialty and appointment type revenue data available."
    )

else:

    fig = px.imshow(
        revenue_specialty_type,
        text_auto=".0f",
        aspect="auto",
        color_continuous_scale=COLOR_SCALE,
        title="Average Revenue by Specialty and Appointment Type",
        labels={
            "x": "Appointment Type",
            "y": "Specialty",
            "color": "Average Revenue (₹)"
        }
    )

    fig.update_traces(
        texttemplate="%{z:,.0f}",
        textfont=dict(size=11),
        hovertemplate=(
            "Specialty: %{y}<br>"
            "Appointment Type: %{x}<br>"
            "Average Revenue: ₹%{z:,.2f}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        template=CHART_TEMPLATE,
        height=max(
            480,
            len(revenue_specialty_type.index) * 38
        ),
        title_x=0.02,
        title_font=dict(
            size=18,
            color="#243B53"
        ),
        font=dict(
            family="Arial",
            size=12,
            color="#52606D"
        ),
        margin=dict(
            l=155,
            r=100,
            t=70,
            b=85
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        coloraxis_colorbar=dict(
            title="Average Revenue (₹)",
            thickness=15,
            len=0.85
        )
    )

    fig.update_xaxes(
        side="bottom",
        tickangle=-25,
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


with st.expander("View Detailed Specialty Revenue Data"):

    st.dataframe(
        revenue_specialty_type,
        use_container_width=True
    )


st.divider()


# ==================================================
# Q3: CITY-WISE REVENUE AND PAYMENT MODE
# ==================================================

st.header("3. City-wise Revenue and Payment Mode Analysis")

st.caption(
    "Identifying cities generating the highest revenue "
    "and understanding payment mode distribution"
)


# --------------------------------------------------
# CITY-WISE REVENUE
# --------------------------------------------------

city_revenue = completed_data.groupby(
    "city"
).agg(
    Total_Appointments=("revenue_realized", "count"),
    Total_Revenue=("revenue_realized", "sum"),
    Average_Revenue=("revenue_realized", "mean")
).reset_index()

city_revenue = city_revenue.sort_values(
    "Total_Revenue",
    ascending=True
)


# --------------------------------------------------
# PAYMENT MODE ANALYSIS
# --------------------------------------------------

payment_mode_summary = completed_data.groupby(
    "payment_mode"
).agg(
    Transaction_Count=("payment_mode", "count"),
    Total_Revenue=("revenue_realized", "sum")
).reset_index()

payment_mode_summary = payment_mode_summary.sort_values(
    "Transaction_Count",
    ascending=True
)


# --------------------------------------------------
# CITY REVENUE CHART
# --------------------------------------------------

fig = px.bar(
    city_revenue,
    x="Total_Revenue",
    y="city",
    orientation="h",
    text="Total_Revenue",
    color="Total_Revenue",
    color_continuous_scale=COLOR_SCALE,
    title="Total Revenue by City"
)

fig.update_traces(
    texttemplate="₹%{x:,.0f}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    xaxis_title="Total Revenue (₹)",
    yaxis_title="City",
    coloraxis_showscale=False,
    margin=dict(
        l=90,
        r=105,
        t=65,
        b=50
    )
)

fig.update_xaxes(
    tickformat=",.0f",
    range=[
        0,
        city_revenue["Total_Revenue"].max() * 1.25
    ],
    showgrid=True,
    gridcolor="#E9EEF5"
)

fig.update_yaxes(
    automargin=True,
    showgrid=False
)

fig = format_chart(
    fig,
    height=430
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


# --------------------------------------------------
# PAYMENT MODE CHART
# --------------------------------------------------

fig = px.bar(
    payment_mode_summary,
    x="Transaction_Count",
    y="payment_mode",
    orientation="h",
    text="Transaction_Count",
    color="Transaction_Count",
    color_continuous_scale=COLOR_SCALE,
    title="Transactions by Payment Mode"
)

fig.update_traces(
    texttemplate="%{x:,}",
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    xaxis_title="Number of Transactions",
    yaxis_title="Payment Mode",
    coloraxis_showscale=False,
    margin=dict(
        l=120,
        r=75,
        t=65,
        b=50
    )
)

fig.update_xaxes(
    range=[
        0,
        payment_mode_summary["Transaction_Count"].max() * 1.20
    ],
    showgrid=True,
    gridcolor="#E9EEF5"
)

fig.update_yaxes(
    automargin=True,
    showgrid=False
)

fig = format_chart(
    fig,
    height=430
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


# --------------------------------------------------
# CITY AND PAYMENT MODE TABLES
# --------------------------------------------------

with st.expander("View Detailed City and Payment Mode Data"):

    st.subheader("City-wise Revenue")

    st.dataframe(
        city_revenue.sort_values(
            "Total_Revenue",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Payment Mode Summary")

    st.dataframe(
        payment_mode_summary.sort_values(
            "Total_Revenue",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ==================================================
# Q4: INSURANCE COVERAGE AND OUT-OF-POCKET EXPENSE
# ==================================================

st.header(
    "4. Insurance Coverage and Patient Out-of-Pocket Expense"
)

st.caption(
    "Understanding how insurance coverage is associated "
    "with the amount paid directly by patients"
)


# --------------------------------------------------
# INSURANCE SUMMARY
# --------------------------------------------------

insurance_summary = completed_data.groupby(
    "insurance_coverage",
    dropna=False
).agg(
    Patient_Count=("insurance_coverage", "size"),
    Average_Fee=("consultation_fee", "mean"),
    Average_Insurance_Covered=("insurance_covered_amount", "mean"),
    Average_Out_of_Pocket=("patient_out_of_pocket", "mean"),
    Total_Out_of_Pocket=("patient_out_of_pocket", "sum")
).round(2).reset_index()


# --------------------------------------------------
# INSURANCE COMPARISON BOXPLOT
# --------------------------------------------------

fig = px.box(
    completed_data,
    x="insurance_coverage",
    y="patient_out_of_pocket",
    color="insurance_coverage",
    color_discrete_sequence=[
        NAVY,
        BLUE,
        "#8DB5D8"
    ],
    title="Out-of-Pocket Expense by Insurance Coverage",
    points=False
)

fig.update_layout(
    template=CHART_TEMPLATE,
    height=470,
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
    xaxis_title="Insurance Coverage",
    yaxis_title="Patient Out-of-Pocket Expense (₹)",
    showlegend=False,
    margin=dict(
        l=55,
        r=35,
        t=70,
        b=55
    ),
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF"
)

fig.update_yaxes(
    tickformat=",.0f",
    showgrid=True,
    gridcolor="#E9EEF5"
)

fig.update_xaxes(
    showgrid=False
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config=CHART_CONFIG
)


# --------------------------------------------------
# INSURANCE SUMMARY TABLE
# --------------------------------------------------

st.subheader("Insurance Coverage Summary")

st.dataframe(
    insurance_summary,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# AVERAGE OUT-OF-POCKET COMPARISON
# --------------------------------------------------

insured = insurance_summary[
    insurance_summary["insurance_coverage"].astype(str).str.lower()
    .isin(["yes", "true", "1"])
]

not_insured = insurance_summary[
    insurance_summary["insurance_coverage"].astype(str).str.lower()
    .isin(["no", "false", "0"])
]


if not insured.empty and not not_insured.empty:

    insured_oop = insured["Average_Out_of_Pocket"].iloc[0]

    uninsured_oop = not_insured["Average_Out_of_Pocket"].iloc[0]

    difference = uninsured_oop - insured_oop

    reduction = (
        difference / uninsured_oop * 100
        if uninsured_oop > 0
        else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average OOP - Insured",
        f"₹{insured_oop:,.2f}"
    )

    col2.metric(
        "Average OOP - Not Insured",
        f"₹{uninsured_oop:,.2f}"
    )

    col3.metric(
        "Difference in Average OOP",
        f"₹{difference:,.2f}",
        f"{reduction:.2f}% lower" if difference >= 0 else None
    )


st.info(
    "Insurance comparison is observational. Differences in "
    "out-of-pocket expenses do not by themselves prove that "
    "insurance caused the entire difference."
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Apollo Hospital Analytics | Financial Performance Dashboard"
)
