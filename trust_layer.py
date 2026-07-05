"""
trust_layer.py
--------------
The Trust Layer is a dedicated data-governance module that inspects the
active dataset and reports on its quality and trustworthiness before it
is used to drive business decisions on the dashboard.

Metrics produced:
  - Missing Values        : total count of null cells
  - Duplicate Records      : fully duplicated rows
  - Data Completeness (%)  : proportion of non-null cells
  - Data Quality Score (%) : composite score (completeness + uniqueness)
  - Trust Score (%)        : final weighted trust indicator
  - Validation Result      : PASSED / FAILED against a minimum threshold
"""

import pandas as pd

TRUST_THRESHOLD = 80.0  # minimum trust score (%) required to "PASS" validation


def compute_missing_values(df: pd.DataFrame) -> int:
    """Return the total number of missing (NaN) cells across the dataset."""
    return int(df.isna().sum().sum())


def compute_duplicate_records(df: pd.DataFrame) -> int:
    """Return the number of fully duplicated rows in the dataset."""
    return int(df.duplicated().sum())


def compute_data_completeness(df: pd.DataFrame) -> float:
    """Return the percentage of non-null cells across the whole dataset."""
    total_cells = df.shape[0] * df.shape[1]
    if total_cells == 0:
        return 0.0
    non_null_cells = total_cells - df.isna().sum().sum()
    return round((non_null_cells / total_cells) * 100, 2)


def compute_uniqueness_score(df: pd.DataFrame) -> float:
    """Return the percentage of rows that are NOT duplicates (uniqueness)."""
    if len(df) == 0:
        return 0.0
    duplicates = df.duplicated().sum()
    return round(((len(df) - duplicates) / len(df)) * 100, 2)


def compute_data_quality_score(df: pd.DataFrame) -> float:
    """
    Composite Data Quality Score combining completeness and uniqueness,
    weighted 60% completeness / 40% uniqueness.
    """
    completeness = compute_data_completeness(df)
    uniqueness = compute_uniqueness_score(df)
    score = (completeness * 0.6) + (uniqueness * 0.4)
    return round(score, 2)


def compute_trust_score(df: pd.DataFrame) -> float:
    """
    Final Trust Score used for governance sign-off. Combines the Data
    Quality Score with a small penalty for any missing critical
    identifier fields (Candidate ID, Application Date).
    """
    quality_score = compute_data_quality_score(df)

    critical_cols = [c for c in ["Candidate ID", "Application Date"] if c in df.columns]
    if critical_cols:
        critical_missing_ratio = df[critical_cols].isna().sum().sum() / (len(df) * len(critical_cols))
        penalty = critical_missing_ratio * 20  # up to 20-point penalty
    else:
        penalty = 0

    trust_score = max(0.0, quality_score - penalty)
    return round(trust_score, 2)


def get_validation_result(trust_score: float) -> str:
    """Return 'PASSED' if the trust score clears the minimum threshold, else 'FAILED'."""
    return "PASSED" if trust_score >= TRUST_THRESHOLD else "FAILED"


def run_trust_layer(df: pd.DataFrame) -> dict:
    """
    Run the full Trust Layer analysis on the given DataFrame and return
    a single dictionary summarizing every metric, ready to be rendered
    as KPI cards / progress bars in the Streamlit UI.
    """
    missing_values = compute_missing_values(df)
    duplicate_records = compute_duplicate_records(df)
    completeness = compute_data_completeness(df)
    quality_score = compute_data_quality_score(df)
    trust_score = compute_trust_score(df)
    validation_result = get_validation_result(trust_score)

    return {
        "missing_values": missing_values,
        "duplicate_records": duplicate_records,
        "data_completeness": completeness,
        "data_quality_score": quality_score,
        "trust_score": trust_score,
        "validation_result": validation_result,
        "threshold": TRUST_THRESHOLD,
    }
