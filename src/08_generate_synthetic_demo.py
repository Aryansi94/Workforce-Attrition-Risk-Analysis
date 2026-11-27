from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# SYNTHETIC WORKFORCE DEMO DATA GENERATOR
# This script uses independently generated fictional records.
# It does not read the supplied internship dataset.
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "demo_outputs" / "reports"

DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

DATA_PATH = DATA_DIR / "demo_workforce_data.csv"
HOTSPOT_PATH = REPORT_DIR / "consolidated_risk_hotspots.csv"

rng = np.random.default_rng(20261127)
N = 1200


def choose(values, probabilities=None, size=N):
    return rng.choice(values, size=size, p=probabilities)


# ------------------------------------------------------------
# 1. Generate fictional employee attributes
# ------------------------------------------------------------

departments = choose(
    ["Research & Development", "Sales", "Human Resources"],
    [0.65, 0.30, 0.05]
)

role_by_department = {
    "Research & Development": [
        "Research Scientist",
        "Laboratory Technician",
        "Manufacturing Director",
        "Healthcare Representative",
        "Research Director",
        "Manager"
    ],
    "Sales": [
        "Sales Executive",
        "Sales Representative",
        "Manager"
    ],
    "Human Resources": [
        "Human Resources",
        "Manager"
    ]
}

job_roles = [
    rng.choice(role_by_department[d]) for d in departments
]

age = np.clip(rng.normal(36, 9, N).round(), 18, 60).astype(int)

gender = choose(["Male", "Female"], [0.58, 0.42])
marital_status = choose(
    ["Single", "Married", "Divorced"],
    [0.32, 0.55, 0.13]
)

education_field = choose(
    ["Life Sciences", "Medical", "Marketing", "Technical Degree",
     "Other", "Human Resources"],
    [0.40, 0.25, 0.12, 0.15, 0.06, 0.02]
)

business_travel = choose(
    ["Travel_Rarely", "Travel_Frequently", "Non-Travel"],
    [0.68, 0.22, 0.10]
)

overtime = choose(["Yes", "No"], [0.30, 0.70])

years_at_company = np.array([
    rng.integers(0, min(40, max(1, a - 17)) + 1)
    for a in age
])

total_working_years = np.array([
    rng.integers(max(0, y), max(y + 1, min(42, a - 17) + 1))
    for a, y in zip(age, years_at_company)
])

years_in_current_role = np.array([
    rng.integers(0, y + 1) for y in years_at_company
])

years_with_curr_manager = np.array([
    rng.integers(0, y + 1) for y in years_at_company
])

years_since_promotion = np.array([
    rng.integers(0, y + 1) for y in years_at_company
])

job_level = np.clip(
    (total_working_years // 7) + 1, 1, 5
).astype(int)

education = choose([1, 2, 3, 4, 5], [0.08, 0.20, 0.40, 0.25, 0.07])
environment_satisfaction = choose([1, 2, 3, 4], [0.12, 0.25, 0.38, 0.25])
job_satisfaction = choose([1, 2, 3, 4], [0.14, 0.24, 0.37, 0.25])
job_involvement = choose([1, 2, 3, 4], [0.06, 0.20, 0.58, 0.16])
relationship_satisfaction = choose([1, 2, 3, 4], [0.10, 0.22, 0.40, 0.28])
work_life_balance = choose([1, 2, 3, 4], [0.08, 0.20, 0.55, 0.17])

distance_from_home = np.clip(
    rng.gamma(shape=2.2, scale=5.0, size=N).round(), 1, 29
).astype(int)

num_companies_worked = np.clip(
    rng.poisson(2.2, N), 0, 9
).astype(int)

training_times_last_year = choose(
    [0, 1, 2, 3, 4, 5, 6],
    [0.03, 0.10, 0.24, 0.34, 0.18, 0.08, 0.03]
)

percent_salary_hike = rng.integers(11, 26, N)
performance_rating = choose([3, 4], [0.84, 0.16])

stock_option_level = choose([0, 1, 2, 3], [0.42, 0.28, 0.20, 0.10])

daily_rate = rng.integers(100, 1501, N)
hourly_rate = rng.integers(30, 101, N)
monthly_rate = rng.integers(2000, 27001, N)

monthly_income = (
    job_level * 2300
    + total_working_years * 105
    + rng.normal(500, 850, N)
).clip(1200, 20000).round().astype(int)


# ------------------------------------------------------------
# 2. Generate synthetic attrition outcomes
# ------------------------------------------------------------

# These are illustrative synthetic relationships, not findings
# about any real company or workforce.

risk_score = (
    0.65 * (overtime == "Yes").astype(float)
    + 0.75 * (years_at_company <= 2).astype(float)
    + 0.35 * (job_satisfaction == 1).astype(float)
    + 0.30 * (environment_satisfaction == 1).astype(float)
    + 0.25 * (work_life_balance == 1).astype(float)
    + 0.25 * (business_travel == "Travel_Frequently").astype(float)
    + 0.20 * (job_involvement == 1).astype(float)
    + 0.15 * (distance_from_home >= 20).astype(float)
)

probability = 1 / (1 + np.exp(-(risk_score - 1.15)))
probability = np.clip(probability, 0.04, 0.65)

attrition = rng.binomial(1, probability, N)


# ------------------------------------------------------------
# 3. Build the 31-column synthetic dataset
# ------------------------------------------------------------

data = pd.DataFrame({
    "Age": age,
    "Attrition": attrition,
    "BusinessTravel": business_travel,
    "DailyRate": daily_rate,
    "Department": departments,
    "DistanceFromHome": distance_from_home,
    "Education": education,
    "EducationField": education_field,
    "EnvironmentSatisfaction": environment_satisfaction,
    "Gender": gender,
    "HourlyRate": hourly_rate,
    "JobInvolvement": job_involvement,
    "JobLevel": job_level,
    "JobRole": job_roles,
    "JobSatisfaction": job_satisfaction,
    "MaritalStatus": marital_status,
    "MonthlyIncome": monthly_income,
    "MonthlyRate": monthly_rate,
    "NumCompaniesWorked": num_companies_worked,
    "OverTime": overtime,
    "PercentSalaryHike": percent_salary_hike,
    "PerformanceRating": performance_rating,
    "RelationshipSatisfaction": relationship_satisfaction,
    "StockOptionLevel": stock_option_level,
    "TotalWorkingYears": total_working_years,
    "TrainingTimesLastYear": training_times_last_year,
    "WorkLifeBalance": work_life_balance,
    "YearsAtCompany": years_at_company,
    "YearsInCurrentRole": years_in_current_role,
    "YearsSinceLastPromotion": years_since_promotion,
    "YearsWithCurrManager": years_with_curr_manager
})

data.to_csv(DATA_PATH, index=False)


# ------------------------------------------------------------
# 4. Derive groups for synthetic hotspot analysis
# ------------------------------------------------------------

data["Age_Group"] = pd.cut(
    data["Age"],
    bins=[17, 25, 35, 45, 55, 100],
    labels=["18-25", "26-35", "36-45", "46-55", "56+"]
)

tenure_bins = [-1, 1, 3, 5, 10, float("inf")]
tenure_labels = [
    "0-1 years", "2-3 years", "4-5 years",
    "6-10 years", "Above 10 years"
]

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


# ------------------------------------------------------------
# 5. Create consolidated synthetic risk-hotspot report
# ------------------------------------------------------------

analysis_dimensions = {
    "Department": "Department",
    "Job Role": "JobRole",
    "Age Group": "Age_Group",
    "Gender": "Gender",
    "Marital Status": "MaritalStatus",
    "Education Field": "EducationField",
    "Company Tenure": "Company_Tenure_Group",
    "Work Experience": "Experience_Group",
    "Current Role Tenure": "Current_Role_Tenure_Group",
    "Manager Tenure": "Manager_Tenure_Group",
    "Overtime": "OverTime",
    "Business Travel": "BusinessTravel",
    "Distance From Home": "Distance_Group",
    "Work-Life Balance": "WorkLifeBalance",
    "Job Involvement": "JobInvolvement",
    "Environment Satisfaction": "EnvironmentSatisfaction",
    "Job Satisfaction": "JobSatisfaction"
}

overall_rate = data["Attrition"].mean() * 100
records = []

for analysis_area, column in analysis_dimensions.items():

    grouped = (
        data.groupby(column, observed=True, dropna=True)
        .agg(
            Total_Employees=("Attrition", "size"),
            Employees_Left=("Attrition", "sum")
        )
        .reset_index()
    )

    grouped["Attrition_Rate"] = (
        grouped["Employees_Left"]
        / grouped["Total_Employees"] * 100
    )

    grouped["Relative_Risk_Index"] = (
        grouped["Attrition_Rate"] / overall_rate * 100
        if overall_rate > 0 else 0
    )

    grouped["Analysis_Area"] = analysis_area
    grouped["Category"] = column
    grouped["Group"] = grouped[column].astype(str)

    def classify(row):
        if row["Total_Employees"] < 20:
            return "Lower"
        if row["Attrition_Rate"] >= overall_rate * 1.5:
            return "High"
        if row["Attrition_Rate"] > overall_rate:
            return "Elevated"
        return "Lower"

    grouped["Risk_Level"] = grouped.apply(classify, axis=1)
    records.append(grouped)

hotspots = pd.concat(records, ignore_index=True)

hotspots = hotspots[[
    "Analysis_Area",
    "Category",
    "Group",
    "Total_Employees",
    "Employees_Left",
    "Attrition_Rate",
    "Relative_Risk_Index",
    "Risk_Level"
]]

hotspots["Attrition_Rate"] = hotspots["Attrition_Rate"].round(2)
hotspots["Relative_Risk_Index"] = (
    hotspots["Relative_Risk_Index"].round(2)
)

hotspots = hotspots.sort_values(
    "Attrition_Rate", ascending=False
).reset_index(drop=True)

hotspots.insert(0, "Risk_Rank", np.arange(1, len(hotspots) + 1))
hotspots.to_csv(HOTSPOT_PATH, index=False)


# ------------------------------------------------------------
# 6. Save synthetic demo summary
# ------------------------------------------------------------

summary_path = REPORT_DIR / "synthetic_demo_summary.txt"

summary_path.write_text(
    "SYNTHETIC WORKFORCE DEMONSTRATION DATA\n"
    "======================================\n"
    "All records were independently generated for demonstration.\n"
    "They do not represent actual employees or any real company.\n\n"
    f"Number of synthetic records: {len(data)}\n"
    f"Number of dataset columns: {len(data.columns) - 6}\n"
    f"Synthetic employees marked as left: {int(data['Attrition'].sum())}\n"
    f"Synthetic attrition rate: {overall_rate:.2f}%\n"
    f"Number of hotspot categories: {len(hotspots)}\n",
    encoding="utf-8"
)

print("\n" + "=" * 60)
print("SYNTHETIC DEMO GENERATION COMPLETED")
print("=" * 60)
print(f"Dataset: {DATA_PATH}")
print(f"Hotspot report: {HOTSPOT_PATH}")
print(f"Rows: {len(data)}")
print(f"Columns: {len(data.columns) - 6} original-schema columns")
print(f"Synthetic attrition rate: {overall_rate:.2f}%")
print(f"Hotspot records: {len(hotspots)}")
print("\nNo original internship data was read or modified.")
