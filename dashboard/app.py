
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Workforce Attrition Risk Dashboard",
    page_icon="\U0001F4CA",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "demo_workforce_data.csv"
REPORT_DIR = BASE_DIR / "demo_outputs" / "reports"
HOTSPOT_PATH = REPORT_DIR / "consolidated_risk_hotspots.csv"

NAVY = "#17365D"
BLUE = "#2878B5"
LIGHT_BLUE = "#75B8E7"
RED = "#D9534F"
ORANGE = "#E69A36"
GREEN = "#31936B"


# ============================================================
# 2. GLOBAL LIGHT THEME AND READABILITY CSS
# ============================================================

st.markdown("""
<style>
    html, body, [data-testid="stAppViewContainer"], .stApp {
        background-color: #F4F7FB !important;
        color: #172B4D !important;
    }

    [data-testid="stHeader"] {
        background-color: #F4F7FB !important;
    }

    [data-testid="stMain"] {
        background-color: #F4F7FB !important;
    }

    .block-container {
        padding-top: 1.7rem !important;
        padding-bottom: 2rem !important;
        max-width: 1500px;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #17365D !important;
        font-weight: 700 !important;
    }

    p, li, span, label, small {
        color: #263B56;
    }

    [data-testid="stSidebar"] {
        background-color: #EAF1FA !important;
    }

    [data-testid="stSidebar"] * {
        color: #17365D !important;
    }

    [data-testid="stSidebar"] [data-baseweb="tag"] {
        background-color: #2878B5 !important;
    }

    [data-testid="stSidebar"] [data-baseweb="tag"] * {
        color: white !important;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #D8E2EF !important;
        border-radius: 12px !important;
        padding: 18px 18px 14px 18px !important;
        box-shadow: 0 2px 7px rgba(23, 54, 93, 0.07);
    }

    [data-testid="stMetricLabel"] p {
        color: #526780 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }

    [data-testid="stMetricValue"] {
        color: #17365D !important;
        font-size: 30px !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricDelta"] {
        color: #31936B !important;
    }

    [data-testid="stDataFrame"] {
        background-color: #FFFFFF !important;
    }

    [data-testid="stTabs"] button {
        color: #17365D !important;
        font-weight: 600 !important;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #1769AA !important;
    }

    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border-color: #B8C9DD !important;
    }

    div[data-baseweb="select"] input {
        color: #17365D !important;
    }

    .dashboard-note {
        background-color: #E5F1FC;
        border-left: 5px solid #2878B5;
        border-radius: 7px;
        padding: 13px 16px;
        color: #17365D !important;
        margin: 12px 0 20px 0;
    }

    .section-note {
        color: #526780 !important;
        font-size: 13px;
    }

    hr {
        border-color: #D7E1EC !important;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. LOAD AND PREPARE DATA
# ============================================================

@st.cache_data
def load_data():

    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "Age", "Attrition", "Department", "JobRole",
        "OverTime", "BusinessTravel", "YearsAtCompany",
        "TotalWorkingYears", "YearsInCurrentRole",
        "YearsWithCurrManager", "DistanceFromHome",
        "Gender", "MaritalStatus", "EducationField",
        "WorkLifeBalance", "JobInvolvement",
        "EnvironmentSatisfaction", "JobSatisfaction",
        "MonthlyIncome"
    ]

    missing_columns = [
        col for col in required_columns if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            "Required columns are missing: "
            + ", ".join(missing_columns)
        )

    # Convert attrition to numeric 0/1
    data["Attrition"] = pd.to_numeric(
        data["Attrition"], errors="coerce"
    )

    # Derived groups used in the analysis scripts
    data["Age_Group"] = pd.cut(
        data["Age"],
        bins=[17, 25, 35, 45, 55, 100],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"]
    )

    tenure_labels = [
        "0-1 years", "2-3 years", "4-5 years",
        "6-10 years", "Above 10 years"
    ]

    tenure_bins = [-1, 1, 3, 5, 10, float("inf")]

    data["Company_Tenure_Group"] = pd.cut(
        data["YearsAtCompany"],
        bins=tenure_bins,
        labels=tenure_labels
    )

    data["Experience_Group"] = pd.cut(
        data["TotalWorkingYears"],
        bins=[-1, 2, 5, 10, 20, float("inf")],
        labels=[
            "0-2 years", "3-5 years", "6-10 years",
            "11-20 years", "Above 20 years"
        ]
    )

    data["Current_Role_Tenure_Group"] = pd.cut(
        data["YearsInCurrentRole"],
        bins=tenure_bins,
        labels=tenure_labels
    )

    data["Manager_Tenure_Group"] = pd.cut(
        data["YearsWithCurrManager"],
        bins=tenure_bins,
        labels=tenure_labels
    )

    data["Distance_Group"] = pd.cut(
        data["DistanceFromHome"],
        bins=[0, 5, 10, 15, 20, float("inf")],
        labels=["1-5", "6-10", "11-15", "16-20", "Above 20"]
    )

    return data


try:
    df = load_data()
except Exception as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()


# ============================================================
# 4. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("Dashboard Controls")
st.sidebar.caption("Choose filters to explore workforce patterns.")

departments = sorted(df["Department"].dropna().unique().tolist())

selected_departments = st.sidebar.multiselect(
    "Department",
    departments,
    default=departments
)

role_source = df[
    df["Department"].isin(selected_departments)
]

available_roles = sorted(
    role_source["JobRole"].dropna().unique().tolist()
)

selected_roles = st.sidebar.multiselect(
    "Job Role",
    available_roles,
    default=available_roles
)

age_groups = [
    str(value) for value in df["Age_Group"].dropna().unique()
]

selected_ages = st.sidebar.multiselect(
    "Age Group",
    age_groups,
    default=age_groups
)

tenure_groups = [
    str(value)
    for value in df["Company_Tenure_Group"].dropna().unique()
]

selected_tenure = st.sidebar.multiselect(
    "Company Tenure",
    tenure_groups,
    default=tenure_groups
)

overtime_values = sorted(df["OverTime"].dropna().unique().tolist())

selected_overtime = st.sidebar.multiselect(
    "Overtime",
    overtime_values,
    default=overtime_values
)

travel_values = sorted(
    df["BusinessTravel"].dropna().unique().tolist()
)

selected_travel = st.sidebar.multiselect(
    "Business Travel",
    travel_values,
    default=travel_values
)

if st.sidebar.button("Reset all filters", use_container_width=True):
    st.rerun()


# ============================================================
# 5. FILTER DATA
# ============================================================

filtered_df = df[
    df["Department"].isin(selected_departments)
    & df["JobRole"].isin(selected_roles)
    & df["Age_Group"].astype(str).isin(selected_ages)
    & df["Company_Tenure_Group"].astype(str).isin(selected_tenure)
    & df["OverTime"].isin(selected_overtime)
    & df["BusinessTravel"].isin(selected_travel)
].copy()

st.title("Workforce Attrition Risk Analysis")
st.subheader("Interactive Workforce Analytics and Risk Hotspot Dashboard")

st.markdown("""
<div class="dashboard-note">
    This dashboard analyzes the supplied workforce attrition dataset.
    The dataset has not been verified as internal Palo Alto Networks
    employee records.
</div>
""", unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("No employees match the selected filters. Please change your filters.")
    st.stop()


# ============================================================
# 6. HELPER FUNCTIONS
# ============================================================

def group_summary(data, column):

    result = (
        data.groupby(column, observed=False)
        .agg(
            Total_Employees=("Attrition", "count"),
            Employees_Left=("Attrition", "sum")
        )
        .reset_index()
    )

    result = result[result["Total_Employees"] > 0].copy()

    result["Employees_Retained"] = (
        result["Total_Employees"] - result["Employees_Left"]
    )

    result["Attrition_Rate"] = (
        result["Employees_Left"]
        / result["Total_Employees"] * 100
    )

    return result


def style_chart(fig, height=420):

    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#263B56"
        ),
        title=dict(
            font=dict(
                size=18,
                color=NAVY
            ),
            x=0.02,
            xanchor="left"
        ),
        legend=dict(
            font=dict(color="#263B56"),
            bgcolor="#FFFFFF"
        ),
        margin=dict(l=35, r=25, t=65, b=45)
    )

    fig.update_xaxes(
        title_font=dict(color=NAVY),
        tickfont=dict(color="#263B56"),
        gridcolor="#E6EDF5",
        zerolinecolor="#C9D5E3"
    )

    fig.update_yaxes(
        title_font=dict(color=NAVY),
        tickfont=dict(color="#263B56"),
        gridcolor="#E6EDF5",
        zerolinecolor="#C9D5E3"
    )

    return fig


def show_chart(fig):

    fig = style_chart(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


def rate_bar(data, x, y="Attrition_Rate", title="", horizontal=False):

    if horizontal:
        fig = px.bar(
            data,
            x=y,
            y=x,
            orientation="h",
            text=data[y].map(lambda value: f"{value:.2f}%"),
            color=y,
            color_continuous_scale=["#B9DDF5", "#1769AA"]
        )
    else:
        fig = px.bar(
            data,
            x=x,
            y=y,
            text=data[y].map(lambda value: f"{value:.2f}%"),
            color=y,
            color_continuous_scale=["#B9DDF5", "#1769AA"]
        )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            color="#17365D",
            size=12
        ),
        cliponaxis=False
    )

    fig.update_layout(
        title=title,
        coloraxis_showscale=False
    )

    return fig


# ============================================================
# 7. EXECUTIVE KPI OVERVIEW
# ============================================================

total_employees = len(filtered_df)
employees_left = int(filtered_df["Attrition"].sum())
employees_retained = total_employees - employees_left

attrition_rate = employees_left / total_employees * 100
retention_rate = employees_retained / total_employees * 100

average_age = filtered_df["Age"].mean()
average_tenure = filtered_df["YearsAtCompany"].mean()
average_income = filtered_df["MonthlyIncome"].mean()

st.markdown("### Executive Overview")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Employees", f"{total_employees:,}")
k2.metric("Employees Left", f"{employees_left:,}")
k3.metric("Attrition Rate", f"{attrition_rate:.2f}%")
k4.metric("Retention Rate", f"{retention_rate:.2f}%")

k5, k6, k7 = st.columns(3)

k5.metric("Average Age", f"{average_age:.1f} years")
k6.metric("Average Company Tenure", f"{average_tenure:.1f} years")
k7.metric("Average Monthly Income", f"{average_income:,.2f}")

st.caption(
    "KPI values above reflect the employees currently selected by the sidebar filters."
)

st.divider()


# ============================================================
# 8. DASHBOARD TABS
# ============================================================

tab_overview, tab_department, tab_demographic, tab_tenure, tab_workload, tab_risk = st.tabs([
    "Overview",
    "Department & Role",
    "Demographics",
    "Tenure Analysis",
    "Workload & Travel",
    "Risk Hotspots"
])


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with tab_overview:

    st.subheader("Workforce Status Distribution")

    col1, col2 = st.columns(2)

    with col1:

        status_data = pd.DataFrame({
            "Employee Status": ["Retained", "Left"],
            "Employees": [employees_retained, employees_left]
        })

        fig = px.pie(
            status_data,
            names="Employee Status",
            values="Employees",
            hole=0.55,
            color="Employee Status",
            color_discrete_map={
                "Retained": BLUE,
                "Left": RED
            },
            title="Employee Retention vs Attrition"
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont=dict(color="white", size=13)
        )

        show_chart(fig)

    with col2:

        age_data = group_summary(filtered_df, "Age_Group")

        fig = rate_bar(
            age_data,
            "Age_Group",
            title="Attrition Rate by Age Group"
        )

        show_chart(fig)

    st.subheader("Department Workforce Distribution")

    dept_data = group_summary(filtered_df, "Department")

    fig = px.bar(
        dept_data,
        x="Department",
        y="Total_Employees",
        text="Total_Employees",
        color="Total_Employees",
        color_continuous_scale=["#B9DDF5", "#1769AA"],
        title="Employee Count by Department"
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(color=NAVY),
        cliponaxis=False
    )

    fig.update_layout(coloraxis_showscale=False)

    show_chart(fig)

    st.subheader("Filtered Workforce Data")

    st.dataframe(
        filtered_df.head(25),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# TAB 2: DEPARTMENT AND JOB ROLE
# ============================================================

with tab_department:

    st.subheader("Department-Wise Attrition")

    dept_data = group_summary(filtered_df, "Department")
    dept_data = dept_data.sort_values(
        "Attrition_Rate",
        ascending=False
    )

    show_chart(
        rate_bar(
            dept_data,
            "Department",
            title="Department Attrition Rate"
        )
    )

    st.dataframe(
        dept_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Job-Role-Wise Attrition")

    role_data = group_summary(filtered_df, "JobRole")
    role_data = role_data.sort_values(
        "Attrition_Rate",
        ascending=True
    )

    show_chart(
        rate_bar(
            role_data,
            "JobRole",
            title="Job Role Attrition Rate",
            horizontal=True
        )
    )

    st.dataframe(
        role_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Department and Job Role Heatmap")

    heatmap_data = (
        filtered_df.pivot_table(
            values="Attrition",
            index="Department",
            columns="JobRole",
            aggfunc="mean"
        ) * 100
    )

    fig = px.imshow(
        heatmap_data,
        text_auto=".1f",
        color_continuous_scale="Blues",
        aspect="auto",
        labels={"color": "Attrition Rate (%)"},
        title="Department vs Job Role Attrition Rate"
    )

    fig.update_traces(
        textfont=dict(color=NAVY, size=12)
    )

    show_chart(fig)


# ============================================================
# TAB 3: DEMOGRAPHICS
# ============================================================

with tab_demographic:

    st.subheader("Demographic Attrition Analysis")

    demographic_options = {
        "Age Group": "Age_Group",
        "Gender": "Gender",
        "Marital Status": "MaritalStatus",
        "Education Field": "EducationField"
    }

    selected_demographic = st.selectbox(
        "Choose a demographic category",
        list(demographic_options.keys()),
        key="demographic_selector"
    )

    demographic_column = demographic_options[selected_demographic]

    demographic_data = group_summary(
        filtered_df,
        demographic_column
    )

    demographic_data = demographic_data.sort_values(
        "Attrition_Rate",
        ascending=False
    )

    show_chart(
        rate_bar(
            demographic_data,
            demographic_column,
            title=f"Attrition Rate by {selected_demographic}"
        )
    )

    st.dataframe(
        demographic_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Age and Gender Comparison")

    age_gender = (
        filtered_df.groupby(
            ["Age_Group", "Gender"],
            observed=False
        )["Attrition"]
        .mean()
        .mul(100)
        .reset_index(name="Attrition_Rate")
    )

    fig = px.bar(
        age_gender,
        x="Age_Group",
        y="Attrition_Rate",
        color="Gender",
        barmode="group",
        text=age_gender["Attrition_Rate"].map(
            lambda value: f"{value:.1f}%"
        ),
        title="Attrition by Age Group and Gender",
        color_discrete_sequence=[BLUE, ORANGE]
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(color=NAVY, size=10),
        cliponaxis=False
    )

    show_chart(fig)


# ============================================================
# TAB 4: TENURE ANALYSIS
# ============================================================

with tab_tenure:

    st.subheader("Employee Tenure and Career Progression")

    tenure_options = {
        "Company Tenure": "Company_Tenure_Group",
        "Total Work Experience": "Experience_Group",
        "Current Role Tenure": "Current_Role_Tenure_Group",
        "Manager Tenure": "Manager_Tenure_Group"
    }

    selected_tenure_type = st.selectbox(
        "Choose a tenure category",
        list(tenure_options.keys()),
        key="tenure_selector"
    )

    tenure_column = tenure_options[selected_tenure_type]

    tenure_data = group_summary(
        filtered_df,
        tenure_column
    )

    show_chart(
        rate_bar(
            tenure_data,
            tenure_column,
            title=f"Attrition by {selected_tenure_type}"
        )
    )

    st.dataframe(
        tenure_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Career Progression Indicators")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Years at Company",
        f"{filtered_df['YearsAtCompany'].mean():.2f}"
    )

    c2.metric(
        "Average Years in Current Role",
        f"{filtered_df['YearsInCurrentRole'].mean():.2f}"
    )

    c3.metric(
        "Average Years with Manager",
        f"{filtered_df['YearsWithCurrManager'].mean():.2f}"
    )


# ============================================================
# TAB 5: WORKLOAD AND TRAVEL
# ============================================================

with tab_workload:

    st.subheader("Workload and Workplace Analysis")

    workload_options = {
        "Overtime": "OverTime",
        "Business Travel": "BusinessTravel",
        "Distance from Home": "Distance_Group",
        "Work-Life Balance": "WorkLifeBalance",
        "Job Involvement": "JobInvolvement",
        "Environment Satisfaction": "EnvironmentSatisfaction",
        "Job Satisfaction": "JobSatisfaction"
    }

    selected_workload = st.selectbox(
        "Choose a workplace factor",
        list(workload_options.keys()),
        key="workload_selector"
    )

    workload_column = workload_options[selected_workload]

    workload_data = group_summary(
        filtered_df,
        workload_column
    )

    show_chart(
        rate_bar(
            workload_data,
            workload_column,
            title=f"Attrition by {selected_workload}"
        )
    )

    st.dataframe(
        workload_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Overtime and Business Travel Comparison")

    cross_data = (
        filtered_df.pivot_table(
            values="Attrition",
            index="OverTime",
            columns="BusinessTravel",
            aggfunc="mean"
        ) * 100
    )

    fig = px.imshow(
        cross_data,
        text_auto=".2f",
        color_continuous_scale="Blues",
        aspect="auto",
        labels={"color": "Attrition Rate (%)"},
        title="Overtime vs Business Travel Attrition"
    )

    fig.update_traces(
        textfont=dict(color=NAVY, size=13)
    )

    show_chart(fig)


# ============================================================
# TAB 6: RISK HOTSPOTS
# ============================================================

with tab_risk:

    st.subheader("Consolidated Attrition Risk Hotspots")

    if HOTSPOT_PATH.exists():

        hotspot_data = pd.read_csv(HOTSPOT_PATH)

        expected_risk_columns = [
            "Analysis_Area",
            "Category",
            "Group",
            "Total_Employees",
            "Employees_Left",
            "Attrition_Rate",
            "Risk_Level"
        ]

        missing_risk_columns = [
            col for col in expected_risk_columns
            if col not in hotspot_data.columns
        ]

        if missing_risk_columns:

            st.error(
                "The risk report does not contain these expected columns: "
                + ", ".join(missing_risk_columns)
            )

        else:

            st.info(
                "The hotspot report shows category-level results from the "
                "full dataset. It is not recalculated using the sidebar filters "
                "and does not predict individual employee attrition."
            )

            minimum_group_size = st.slider(
                "Minimum employees in a category",
                min_value=1,
                max_value=100,
                value=20,
                key="minimum_group_size"
            )

            risk_data = hotspot_data[
                hotspot_data["Total_Employees"] >= minimum_group_size
            ].copy()

            risk_data = risk_data.sort_values(
                "Attrition_Rate",
                ascending=False
            )

            if risk_data.empty:

                st.warning(
                    "No risk categories meet this minimum group size."
                )

            else:

                risk_data["Hotspot"] = (
                    risk_data["Category"].astype(str)
                    + ": "
                    + risk_data["Group"].astype(str)
                )

                st.markdown("#### Highest Attrition Risk Categories")

                display_columns = [
                    col for col in [
                        "Risk_Rank",
                        "Analysis_Area",
                        "Category",
                        "Group",
                        "Total_Employees",
                        "Employees_Left",
                        "Attrition_Rate",
                        "Relative_Risk_Index",
                        "Risk_Level"
                    ]
                    if col in risk_data.columns
                ]

                st.dataframe(
                    risk_data[display_columns],
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("#### Top 10 Risk Hotspots")

                top_risks = risk_data.head(10).sort_values(
                    "Attrition_Rate",
                    ascending=True
                )

                fig = px.bar(
                    top_risks,
                    x="Attrition_Rate",
                    y="Hotspot",
                    orientation="h",
                    text=top_risks["Attrition_Rate"].map(
                        lambda value: f"{value:.2f}%"
                    ),
                    color="Risk_Level",
                    color_discrete_map={
                        "High": RED,
                        "Elevated": ORANGE,
                        "Lower": BLUE
                    },
                    title="Top 10 Workforce Attrition Hotspots"
                )

                fig.update_traces(
                    textposition="outside",
                    textfont=dict(color=NAVY, size=11),
                    cliponaxis=False
                )

                show_chart(fig)

                st.markdown("#### Risk Classification Distribution")

                risk_counts = (
                    risk_data["Risk_Level"]
                    .value_counts()
                    .reindex(
                        ["High", "Elevated", "Lower"],
                        fill_value=0
                    )
                    .rename_axis("Risk Level")
                    .reset_index(name="Number of Categories")
                )

                fig = px.bar(
                    risk_counts,
                    x="Risk Level",
                    y="Number of Categories",
                    text="Number of Categories",
                    color="Risk Level",
                    color_discrete_map={
                        "High": RED,
                        "Elevated": ORANGE,
                        "Lower": BLUE
                    },
                    title="Number of Categories by Risk Level"
                )

                fig.update_traces(
                    textposition="outside",
                    textfont=dict(color=NAVY),
                    cliponaxis=False
                )

                show_chart(fig)

                st.download_button(
                    label="Download Consolidated Risk Report",
                    data=hotspot_data.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name="consolidated_risk_hotspots.csv",
                    mime="text/csv"
                )

    else:

        st.warning(
            "Risk hotspot report not found. Run "
            "python src/07_risk_hotspot_analysis.py first."
        )


# ============================================================
# 9. FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#526780;
    background-color:#EAF1FA;
    padding:16px;
    border-radius:8px;
">
    <b style="color:#17365D;">
        Workforce Attrition Risk Analysis Dashboard
    </b><br>
    Python | Pandas | Plotly | Streamlit
</div>
""", unsafe_allow_html=True)



