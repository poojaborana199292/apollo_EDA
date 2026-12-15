
import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Reminder & Engagement Effectiveness | Apollo",
    layout="wide"
)


# --------------------------------------------------
# GLOBAL STYLING
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FB;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2rem;
}

h1 {
    color: #17365D;
    font-weight: 700;
}

h2, h3 {
    color: #24476B;
    font-weight: 600;
}

[data-testid="stSidebar"] {
    background-color: #EEF3F8;
}

[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

.kpi-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 18px;
    padding: 22px 18px;
    min-height: 135px;
    box-shadow: 0 4px 12px rgba(31, 65, 100, 0.06);
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 13px;
}

.kpi-label {
    color: #64748B;
    font-size: 15px;
    font-weight: 500;
    line-height: 1.4;
}

.kpi-value {
    color: #17365D;
    font-size: clamp(21px, 1.7vw, 30px);
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# COMMON CHART FORMATTING
# --------------------------------------------------

def format_chart(fig, height=450):

    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=12,
            color="#334155"
        ),
        title=dict(
            font=dict(
                size=17,
                color="#17365D"
            ),
            x=0.02,
            xanchor="left"
        ),
        margin=dict(
            l=45,
            r=45,
            t=75,
            b=65
        ),
        hoverlabel=dict(
            bgcolor="white",
            font_size=12
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E9EEF5",
        zeroline=False,
        automargin=True
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E9EEF5",
        zeroline=False,
        automargin=True
    )

    return fig


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    file_path = "Data/apollo_appointments_fact.csv"

    df = pd.read_csv(file_path)

    df["appointment_status"] = (
        df["appointment_status"]
        .astype(str)
        .str.strip()
    )

    df["appointment_date"] = pd.to_datetime(
        df["appointment_date"],
        errors="coerce"
    )

    return df


df = load_data()


# --------------------------------------------------
# VALID APPOINTMENT RECORDS
# --------------------------------------------------

valid_statuses = [
    "Completed",
    "No-Show",
    "Cancelled"
]

df = df[
    df["appointment_status"].isin(valid_statuses)
].copy()


# --------------------------------------------------
# YEAR FILTER
# --------------------------------------------------

st.sidebar.header("Engagement Filters")

if df["appointment_date"].notna().any():

    df["Year"] = df["appointment_date"].dt.year

    available_years = sorted(
        df["Year"].dropna().unique().astype(int).tolist()
    )

    selected_years = st.sidebar.multiselect(
        "Select Year",
        options=available_years,
        default=available_years
    )

    if selected_years:

        df = df[
            df["Year"].isin(selected_years)
        ].copy()

    else:

        st.warning("Please select at least one year.")
        st.stop()


if df.empty:

    st.warning(
        "No appointment records available for the selected filters."
    )

    st.stop()


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("Reminder and Engagement Effectiveness")

st.caption(
    "Analysis of reminder performance, previous no-show history "
    "and patient engagement"
)

st.divider()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def calculate_no_show_rate(data, group_column):

    result = (
        data.groupby(group_column, dropna=False)
        .agg(
            Total_Records=("appointment_status", "size"),
            Completed=(
                "appointment_status",
                lambda x: (x == "Completed").sum()
            ),
            No_Show=(
                "appointment_status",
                lambda x: (x == "No-Show").sum()
            ),
            Cancelled=(
                "appointment_status",
                lambda x: (x == "Cancelled").sum()
            )
        )
        .reset_index()
    )

    result["No_Show_Rate"] = (
        result["No_Show"] / result["Total_Records"] * 100
    )

    result["Completion_Rate"] = (
        result["Completed"] / result["Total_Records"] * 100
    )

    return result


def format_percentage(value):

    return f"{value:.2f}%"


def format_table(data):

    return data.style.format({
        "No_Show_Rate": "{:.2f}%",
        "Completion_Rate": "{:.2f}%"
    })


# --------------------------------------------------
# KPI SECTION
# --------------------------------------------------

total_appointments = len(df)

completed_count = (
    df["appointment_status"] == "Completed"
).sum()

no_show_count = (
    df["appointment_status"] == "No-Show"
).sum()

cancelled_count = (
    df["appointment_status"] == "Cancelled"
).sum()

overall_no_show_rate = (
    no_show_count / total_appointments * 100
    if total_appointments else 0
)


st.subheader("Overall Engagement Performance")


col1, col2, col3, col4 = st.columns(4, gap="medium")


with col1:

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Appointments</div>
        <div class="kpi-value">{total_appointments:,}</div>
    </div>
    """, unsafe_allow_html=True)


with col2:

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Completed Appointments</div>
        <div class="kpi-value">{completed_count:,}</div>
    </div>
    """, unsafe_allow_html=True)


with col3:

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">No-Show Appointments</div>
        <div class="kpi-value">{no_show_count:,}</div>
    </div>
    """, unsafe_allow_html=True)


with col4:

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Overall No-Show Rate</div>
        <div class="kpi-value">{format_percentage(overall_no_show_rate)}</div>
    </div>
    """, unsafe_allow_html=True)


st.divider()


# ==================================================
# Q1: REMINDER EFFECTIVENESS
# ==================================================

st.header("1. Reminder Type vs No-Show Rate")

st.markdown(
    "**Business Question:** How much does reminder type reduce "
    "no-show rates compared to patients who receive no reminders?"
)


reminder_data = df.copy()

reminder_data["reminder_type"] = (
    reminder_data["reminder_type"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
)


reminder_summary = calculate_no_show_rate(
    reminder_data,
    "reminder_type"
)


reminder_summary = reminder_summary.sort_values(
    "No_Show_Rate",
    ascending=False
)


# --------------------------------------------------
# Reminder Effectiveness Chart
# --------------------------------------------------


fig1 = px.bar(
    reminder_summary,
    x="reminder_type",
    y="No_Show_Rate",
    text="No_Show_Rate",
    color="No_Show_Rate",
    color_continuous_scale=[
        [0, "#174A7E"],
        [0.5, "#2166A5"],
        [1, "#0B2F50"]
    ],
    title="No-Show Rate by Reminder Type",
    labels={
        "reminder_type": "Reminder Type",
        "No_Show_Rate": "No-Show Rate (%)"
    }
)

fig1.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    textfont=dict(
        size=13,
        color="#17365D"
    ),
    cliponaxis=False,
    marker_line_color="#12395D",
    marker_line_width=1
)

fig1.update_layout(
    yaxis_title="No-Show Rate (%)",
    xaxis_title="Reminder Type",
    coloraxis_showscale=False,
    yaxis=dict(
        range=[
            0,
            reminder_summary["No_Show_Rate"].max() * 1.25
        ]
    ),
    margin=dict(
        l=45,
        r=45,
        t=75,
        b=90
    )
)

fig1 = format_chart(fig1, height=480)

st.plotly_chart(
    fig1,
    use_container_width=True,
    config={"displayModeBar": False}
)

# --------------------------------------------------
# Reminder Performance Details
# --------------------------------------------------

st.subheader("Reminder Performance Details")

st.dataframe(
    format_table(reminder_summary),
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# Comparison Against No Reminder
# --------------------------------------------------

no_reminder = reminder_summary[
    reminder_summary["reminder_type"] == "No Reminder"
]


if not no_reminder.empty:

    baseline_rate = no_reminder["No_Show_Rate"].iloc[0]

    comparison = reminder_summary[
        reminder_summary["reminder_type"] != "No Reminder"
    ].copy()

    comparison["Reduction_vs_No_Reminder_pp"] = (
        baseline_rate - comparison["No_Show_Rate"]
    )

    comparison["Relative_Reduction_pct"] = (
        comparison["Reduction_vs_No_Reminder_pp"]
        / baseline_rate * 100
        if baseline_rate > 0 else 0
    )

    st.subheader("Reduction Compared with No Reminder")

    st.dataframe(
        comparison[
            [
                "reminder_type",
                "No_Show_Rate",
                "Reduction_vs_No_Reminder_pp",
                "Relative_Reduction_pct"
            ]
        ].style.format({
            "No_Show_Rate": "{:.2f}%",
            "Reduction_vs_No_Reminder_pp": "{:.2f}",
            "Relative_Reduction_pct": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    best_reminder = comparison.loc[
        comparison["No_Show_Rate"].idxmin()
    ]

    st.info(
        f"Lowest observed No-Show Rate: "
        f"{best_reminder['reminder_type']} "
        f"({best_reminder['No_Show_Rate']:.2f}%). "
        f"This is "
        f"{best_reminder['Reduction_vs_No_Reminder_pp']:.2f} "
        f"percentage points lower than the No Reminder group."
    )


st.caption(
    "These are observational comparisons. "
    "They do not establish that reminders alone caused the reduction."
)


st.divider()


# ==================================================
# Q2: PRIOR NO-SHOW HISTORY
# ==================================================

st.header("2. Previous No-Show History vs Current Behaviour")

st.markdown(
    "**Business Question:** Does prior no-show history predict "
    "future no-show behaviour?"
)


history_data = df.copy()

history_data["patient_prior_no_shows"] = pd.to_numeric(
    history_data["patient_prior_no_shows"],
    errors="coerce"
)


history_data = history_data.dropna(
    subset=["patient_prior_no_shows"]
).copy()


history_data["Prior_No_Show_Group"] = pd.cut(
    history_data["patient_prior_no_shows"],
    bins=[-1, 0, 1, 2, float("inf")],
    labels=[
        "No Previous No-Show",
        "1 Previous No-Show",
        "2 Previous No-Shows",
        "3+ Previous No-Shows"
    ]
)


history_summary = calculate_no_show_rate(
    history_data,
    "Prior_No_Show_Group"
)


history_order = [
    "No Previous No-Show",
    "1 Previous No-Show",
    "2 Previous No-Shows",
    "3+ Previous No-Shows"
]


history_summary["Prior_No_Show_Group"] = pd.Categorical(
    history_summary["Prior_No_Show_Group"],
    categories=history_order,
    ordered=True
)


history_summary = history_summary.sort_values(
    "Prior_No_Show_Group"
)


# --------------------------------------------------
# Prior History Line Chart
# --------------------------------------------------

fig2 = px.line(
    history_summary,
    x="Prior_No_Show_Group",
    y="No_Show_Rate",
    markers=True,
    text="No_Show_Rate",
    title="Current No-Show Rate by Previous No-Show History",
    category_orders={
        "Prior_No_Show_Group": history_order
    },
    labels={
        "Prior_No_Show_Group": "Previous No-Show History",
        "No_Show_Rate": "Current No-Show Rate (%)"
    }
)


fig2.update_traces(
    texttemplate="%{y:.2f}%",
    textposition="top center",
    line=dict(
        width=3,
        color="#2878B5"
    ),
    marker=dict(
        size=12,
        color="#174A7E"
    ),
    hovertemplate=(
        "<b>%{x}</b><br>"
        "Current No-Show Rate: %{y:.2f}%"
        "<extra></extra>"
    )
)


fig2.update_layout(
    yaxis_title="Current No-Show Rate (%)",
    xaxis_title="Previous No-Show History",
    margin=dict(
        l=45,
        r=45,
        t=75,
        b=75
    )
)


fig2 = format_chart(fig2, height=460)


st.plotly_chart(
    fig2,
    use_container_width=True,
    config={"displayModeBar": False}
)


# --------------------------------------------------
# History Details
# --------------------------------------------------

st.subheader("Previous No-Show History Details")

st.dataframe(
    format_table(history_summary),
    use_container_width=True,
    hide_index=True
)


if not history_summary.empty:

    highest_history = history_summary.loc[
        history_summary["No_Show_Rate"].idxmax()
    ]

    lowest_history = history_summary.loc[
        history_summary["No_Show_Rate"].idxmin()
    ]

    st.info(
        f"Highest current No-Show Rate: "
        f"{highest_history['Prior_No_Show_Group']} "
        f"({highest_history['No_Show_Rate']:.2f}%). "
        f"Lowest: "
        f"{lowest_history['Prior_No_Show_Group']} "
        f"({lowest_history['No_Show_Rate']:.2f}%)."
    )


st.divider()


# ==================================================
# Q3: MEMBERSHIP AND REPEAT PATIENTS
# ==================================================

st.header("3. Membership and Repeat Visits vs Attendance")

st.markdown(
    "**Business Question:** Do Apollo members and repeat patients "
    "show better attendance than non-members and first-time patients?"
)


# --------------------------------------------------
# A. MEMBERSHIP ANALYSIS
# --------------------------------------------------

st.subheader("A. Apollo Membership vs Attendance")


membership_data = df.copy()

membership_data["apollo_member"] = (
    membership_data["apollo_member"]
    .fillna("Unknown")
    .astype(str)
    .str.strip()
)


membership_summary = calculate_no_show_rate(
    membership_data,
    "apollo_member"
)


membership_summary = membership_summary.rename(
    columns={
        "apollo_member": "Membership"
    }
)


# --------------------------------------------------
# Membership Chart
# --------------------------------------------------

fig3 = px.bar(
    membership_summary,
    x="Membership",
    y="No_Show_Rate",
    text="No_Show_Rate",
    color="Membership",
    color_discrete_sequence=[
        "#2878B5",
        "#76A9D1",
        "#A8C9E2"
    ],
    title="No-Show Rate: Apollo Members vs Non-Members",
    labels={
        "No_Show_Rate": "No-Show Rate (%)",
        "Membership": "Membership Status"
    }
)


fig3.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)


fig3.update_layout(
    yaxis_title="No-Show Rate (%)",
    showlegend=False,
    margin=dict(
        l=45,
        r=45,
        t=75,
        b=65
    )
)


fig3 = format_chart(fig3, height=430)


st.plotly_chart(
    fig3,
    use_container_width=True,
    config={"displayModeBar": False}
)


st.subheader("Membership Performance Details")


st.dataframe(
    format_table(membership_summary),
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# B. FIRST-TIME VS REPEAT PATIENT ANALYSIS
# --------------------------------------------------

st.subheader("B. First-Time vs Repeat Patients")


visit_data = df.copy()

visit_data["is_first_visit"] = pd.to_numeric(
    visit_data["is_first_visit"],
    errors="coerce"
)


visit_data = visit_data.dropna(
    subset=["is_first_visit"]
).copy()


visit_data["Patient_Type"] = visit_data[
    "is_first_visit"
].map({
    1: "First-Time Patient",
    0: "Repeat Patient"
})


visit_summary = calculate_no_show_rate(
    visit_data,
    "Patient_Type"
)


# --------------------------------------------------
# Patient Type Chart
# --------------------------------------------------

fig4 = px.bar(
    visit_summary,
    x="Patient_Type",
    y="No_Show_Rate",
    text="No_Show_Rate",
    color="Patient_Type",
    color_discrete_map={
        "First-Time Patient": "#D97757",
        "Repeat Patient": "#2878B5"
    },
    title="No-Show Rate: First-Time vs Repeat Patients",
    labels={
        "Patient_Type": "Patient Type",
        "No_Show_Rate": "No-Show Rate (%)"
    }
)


fig4.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside",
    cliponaxis=False
)


fig4.update_layout(
    yaxis_title="No-Show Rate (%)",
    showlegend=False,
    margin=dict(
        l=45,
        r=45,
        t=75,
        b=65
    )
)


fig4 = format_chart(fig4, height=430)


st.plotly_chart(
    fig4,
    use_container_width=True,
    config={"displayModeBar": False}
)


st.subheader("Patient Visit Performance Details")


st.dataframe(
    format_table(visit_summary),
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# FIRST-TIME VS REPEAT INSIGHT
# --------------------------------------------------

first_time = visit_summary[
    visit_summary["Patient_Type"] == "First-Time Patient"
]


repeat = visit_summary[
    visit_summary["Patient_Type"] == "Repeat Patient"
]


if not first_time.empty and not repeat.empty:

    first_time_rate = first_time["No_Show_Rate"].iloc[0]

    repeat_rate = repeat["No_Show_Rate"].iloc[0]

    difference = first_time_rate - repeat_rate

    st.info(
        f"First-time patients have a No-Show Rate of "
        f"{first_time_rate:.2f}%, compared with "
        f"{repeat_rate:.2f}% for repeat patients. "
        f"The difference is "
        f"{difference:.2f} percentage points."
    )

    if first_time["Completed"].iloc[0] == 0:

        st.warning(
            "Data-quality finding: First-time patients have zero "
            "Completed appointments in this dataset. Investigate "
            "the source records and visit classification before "
            "drawing conclusions about their attendance."
        )


# ==================================================
# DATA INTERPRETATION NOTES
# ==================================================

st.divider()

st.header("Data Interpretation Notes")


st.markdown("""
- Scheduled appointments are excluded from all calculations.
- No-Show Rate uses Completed, No-Show and Cancelled appointments.
- Reminder comparisons show association, not proven causation.
- Prior no-show history is a useful risk indicator, but does not
  establish that a patient will miss a future appointment.
- First-time patient records require additional validation because
  the available data shows zero completed appointments for this group.
""")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Apollo Hospital | Reminder & Engagement Effectiveness Dashboard"
)
