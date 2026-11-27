# Workforce Attrition Risk Analysis
### Interactive Workforce Analytics and Risk Hotspot Dashboard

## 1. Project Overview

This project demonstrates an interactive workforce attrition analytics dashboard developed using Python, Pandas, Plotly, and Streamlit.

It explores workforce patterns, employee attrition, demographic segments, employee tenure, workload indicators, and category-level risk hotspots through interactive visualizations.

## 2. Important Data Disclaimer

**This is a synthetic demonstration project.**

- All employee records are fictional and independently generated.
- All attrition figures, charts, and risk hotspots are based exclusively on synthetic demonstration data.
- This project does not contain or represent internal Palo Alto Networks employee records.
- It does not represent the workforce or employment conditions of any real organization.
- It is not designed or validated for individual employee prediction or real-world employment decisions.

## 3. Dashboard Features

- Executive workforce overview and key performance indicators.
- Department-wise and job-role attrition analysis.
- Demographic attrition patterns.
- Employee tenure analysis.
- Workload and business-travel analysis.
- Interactive category-level risk hotspot analysis.
- Sidebar filters for exploring workforce segments.

## 4. Technology Stack

- Python
- Pandas
- Streamlit
- Plotly
- Git and GitHub

## 5. Project Structure

```text
Workforce_Attrition_Risk_Analysis/
├── dashboard/
│   └── app.py
├── data/
│   └── demo_workforce_data.csv
├── demo_outputs/
│   └── reports/
│       ├── consolidated_risk_hotspots.csv
│       └── synthetic_demo_summary.txt
├── src/
│   └── 08_generate_synthetic_demo.py
├── .streamlit/
│   └── config.toml
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Synthetic Data Generation

The demonstration dataset is generated independently using:

```bash
python src/08_generate_synthetic_demo.py
```

The generator creates fictional workforce records and a corresponding category-level hotspot report.

The synthetic dataset is not derived from any real organization's employee data.

## 7. Risk Hotspot Methodology

The dashboard uses descriptive, category-level comparisons to illustrate relative attrition patterns.

For demonstration purposes:

- High: category attrition rate is at least 1.5 times the overall synthetic attrition rate.
- Elevated: category attrition rate is above the overall synthetic attrition rate.
- Lower: category attrition rate is at or below the overall synthetic attrition rate, or the group has fewer than 20 employees.

These illustrative thresholds are not validated predictive risk scores. The analysis does not establish causation.

## 8. Run Locally

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Workforce_Attrition_Risk_Analysis
```

### Step 2: Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Launch the dashboard

```bash
streamlit run dashboard/app.py
```

## 9. Responsible Data Handling

The original internship dataset and all reports and visualizations derived from it are kept outside the public repository.

Only independently generated synthetic demonstration data and the associated public dashboard are intended for publication.

## 10. Author

**Aryan Singh**

## 11. Project Purpose

Developed as an internship portfolio demonstration of workforce analytics, data visualization, and interactive dashboard development.