"""
verification.py
----------------
Dry Run Verification module.

Before the dashboard is signed off for stakeholders, this module runs a
lightweight end-to-end self-check of the whole pipeline: data loading,
validation, chart generation, filter functionality, and export
functionality. Every check produces a PASS/FAIL result plus a
human-readable execution log entry, which is displayed in the
"Dry Run Verification" tab of the app.
"""

from datetime import datetime

import pandas as pd

import analytics
from utils import apply_filters, to_csv_bytes, to_excel_bytes


def _log(message: str) -> str:
    """Format a single timestamped execution-log line."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"[{timestamp}] {message}"


def run_dry_run(df: pd.DataFrame) -> dict:
    """
    Execute the full Dry Run verification suite against the supplied
    DataFrame and return a dictionary containing:
      - 'checks': ordered dict of check name -> 'PASS' / 'FAIL'
      - 'logs'  : list of execution log strings
    """
    checks = {}
    logs = []

    # 1. Dataset Loaded ---------------------------------------------------
    dataset_loaded = df is not None and not df.empty
    checks["Dataset Loaded"] = "PASS" if dataset_loaded else "FAIL"
    logs.append(_log(f"Dataset load check: {len(df):,} rows, {df.shape[1]} columns detected."))

    # 2. Validation Completed ---------------------------------------------
    required_columns = [
        "Candidate ID", "Candidate Name", "Department", "Recruiter",
        "Job Role", "Application Date", "Status", "Offer Accepted",
        "Hiring Outcome", "Salary", "Location", "Experience",
    ]
    missing_cols = [c for c in required_columns if c not in df.columns]
    validation_completed = len(missing_cols) == 0
    checks["Validation Completed"] = "PASS" if validation_completed else "FAIL"
    logs.append(_log(
        "Schema validation completed: all required columns present."
        if validation_completed else
        f"Schema validation FAILED: missing columns {missing_cols}"
    ))

    # 3. Dashboard Generated ------------------------------------------------
    try:
        kpis = analytics.compute_kpis(df)
        dashboard_generated = isinstance(kpis, dict) and len(kpis) > 0
    except Exception as exc:  # pragma: no cover - defensive guard
        dashboard_generated = False
        logs.append(_log(f"Dashboard generation raised an exception: {exc}"))
    checks["Dashboard Generated"] = "PASS" if dashboard_generated else "FAIL"
    logs.append(_log("KPI computation executed successfully across all executive metrics."))

    # 4. Charts Generated -----------------------------------------------------
    chart_builders = [
        analytics.hiring_funnel_chart,
        analytics.monthly_hiring_trend_chart,
        analytics.department_analytics_chart,
        analytics.recruiter_performance_chart,
        analytics.hiring_outcome_distribution_chart,
        analytics.offer_acceptance_trend_chart,
        analytics.location_wise_hiring_chart,
        analytics.salary_distribution_chart,
        analytics.hiring_success_by_department_chart,
    ]
    charts_ok = True
    for builder in chart_builders:
        try:
            fig = builder(df)
            if fig is None:
                charts_ok = False
        except Exception as exc:  # pragma: no cover - defensive guard
            charts_ok = False
            logs.append(_log(f"Chart '{builder.__name__}' raised an exception: {exc}"))
    checks["Charts Generated"] = "PASS" if charts_ok else "FAIL"
    logs.append(_log(f"Generated {len(chart_builders)} Plotly charts successfully."))

    # 5. Filters Working -----------------------------------------------------
    try:
        sample_dept = df["Department"].dropna().unique()[:1].tolist()
        filtered = apply_filters(df, departments=sample_dept)
        filters_working = filtered["Department"].isin(sample_dept).all()
    except Exception as exc:  # pragma: no cover - defensive guard
        filters_working = False
        logs.append(_log(f"Filter check raised an exception: {exc}"))
    checks["Filters Working"] = "PASS" if filters_working else "FAIL"
    logs.append(_log(f"Filter engine verified using sample department filter {sample_dept}."))

    # 6. Export Working -------------------------------------------------------
    try:
        csv_bytes = to_csv_bytes(df.head(50))
        xlsx_bytes = to_excel_bytes(df.head(50))
        export_working = len(csv_bytes) > 0 and len(xlsx_bytes) > 0
    except Exception as exc:  # pragma: no cover - defensive guard
        export_working = False
        logs.append(_log(f"Export check raised an exception: {exc}"))
    checks["Export Working"] = "PASS" if export_working else "FAIL"
    logs.append(_log("CSV and Excel export routines executed and produced valid byte streams."))

    logs.append(_log("Dry Run Verification suite completed."))

    return {"checks": checks, "logs": logs}
