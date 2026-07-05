# PlaceMux – Hiring Outcome Dashboard

**Phase 2 · Task 15 (Week 4) — Trust Layer Integration & Dry Run**

A production-ready Streamlit analytics dashboard that gives business
stakeholders a clear, trustworthy, real-time view of the end-to-end
hiring pipeline — from application to interview, offer, offer
acceptance, and final hire — backed by a dedicated data-governance
Trust Layer and an automated Dry Run verification suite.

---

## 1. Project Overview

PlaceMux turns raw recruitment activity into an executive-ready
dashboard. It automatically generates (or loads) a realistic
30,000-record hiring dataset, computes executive KPIs, renders nine
interactive Plotly visualizations, and — critically for stakeholder
trust — runs a **Trust Layer** data-quality audit and a **Dry Run**
self-verification of the whole pipeline before any number is shown on
screen.

---

## 2. Features

### Executive KPIs
- Total Applications
- Interviews
- Offers
- Offer Accepted
- Hires
- Rejections
- Acceptance Rate
- Hiring Success Rate

### Interactive Filters
- Department
- Recruiter
- Job Role
- Status
- Application Date Range

### Charts (Plotly, fully interactive)
1. Hiring Funnel
2. Monthly Hiring Trend
3. Department Analytics
4. Recruiter Performance
5. Hiring Outcome Distribution
6. Offer Acceptance Trend
7. Location-wise Hiring
8. Salary Distribution
9. Hiring Success Rate by Department

### Trust Layer
- Missing Values
- Duplicate Records
- Data Completeness
- Data Quality Score
- Trust Score
- Validation Result (PASSED / FAILED) with progress-bar visualizations

### Dry Run Verification
- Dataset Loaded
- Validation Completed
- Dashboard Generated
- Charts Generated
- Filters Working
- Export Working
- Full execution log with timestamps

### Export
- CSV export
- Excel (.xlsx) export via OpenPyXL

### Performance
- `@st.cache_data` for dataset loading
- Vectorized Pandas/NumPy operations throughout the data generator and analytics layer
- Modular architecture separating data, analytics, governance, and verification concerns

---

## 3. Architecture

```
                ┌────────────────────┐
                │     app.py         │  Streamlit UI (5 tabs)
                └─────────┬──────────┘
                          │
        ┌─────────────────┼─────────────────┬───────────────────┐
        ▼                 ▼                 ▼                   ▼
  utils.py          analytics.py      trust_layer.py     verification.py
  (load/filter/      (KPIs & Plotly     (data quality &     (Dry Run
   export data)        charts)           trust scoring)      self-checks)
        │
        ▼
  data_generator.py
  (synthetic hiring
   dataset builder)
        │
        ▼
  data/hiring_dataset.csv
```

Each module has a single, clearly-scoped responsibility, making the
codebase easy to test, extend, and maintain independently of the
Streamlit presentation layer.

---

## 4. Folder Structure

```
PlaceMux_Task15/
│
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md                # This file
├── utils.py                 # Data loading, filtering, export helpers
├── analytics.py              # KPI calculations & Plotly chart builders
├── trust_layer.py            # Data quality / trust scoring module
├── verification.py           # Dry Run verification suite
├── data_generator.py         # Synthetic hiring dataset generator
│
├── data/
│   └── hiring_dataset.csv    # Auto-generated on first run if missing
│
├── assets/                   # Static assets (logos, icons, etc.)
│
└── screenshots/               # Dashboard screenshots for documentation
```

---

## 5. Installation

```bash
# 1. Clone / unzip the project
cd PlaceMux_Task15

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 6. How to Run

```bash
streamlit run app.py
```

The app will open automatically in your default browser at
`http://localhost:8501`. On first launch, if `data/hiring_dataset.csv`
does not exist, a realistic 30,000-record dataset is generated
automatically — no manual setup required.

---

## 7. Screenshots

Place dashboard screenshots inside the `screenshots/` folder, for example:

- `screenshots/executive_overview.png`
- `screenshots/analytics_charts.png`
- `screenshots/trust_layer.png`
- `screenshots/dry_run_verification.png`
- `screenshots/export_tab.png`

(Screenshots should be captured after running the app locally, since
image binaries are not embedded in this source distribution.)

---

## 8. Future Enhancements

- Role-based authentication for HR vs. Executive dashboard views
- Live database / ATS integration (e.g. Greenhouse, Lever, Workday) in place of static CSV
- Predictive attrition & time-to-hire forecasting using ML models
- Automated PDF report generation for weekly stakeholder briefings
- Alerting when the Trust Score drops below the governance threshold
- Multi-language / multi-currency support for global hiring teams

---

## 9. Tech Stack

- **Python 3.9+**
- **Streamlit** — interactive web app framework
- **Pandas / NumPy** — data processing
- **Plotly** — interactive visualizations
- **OpenPyXL** — Excel export

---

## 10. License & Ownership

Internal analytics deliverable — PlaceMux Phase 2, Task 15 (Week 4).
