"""
app.py
------
PlaceMux - Hiring Outcome Dashboard
Main Streamlit application entry point.

This module wires together the data layer (utils / data_generator),
the analytics layer (analytics.py), the governance layer
(trust_layer.py) and the verification layer (verification.py) into a
single, polished, multi-tab dashboard for business stakeholders.
"""

import pandas as pd
import streamlit as st

import analytics
import trust_layer
import verification
from utils import apply_filters, load_data, to_csv_bytes, to_excel_bytes, format_currency

# ----------------------------------------------------------------------
# Page configuration
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="PlaceMux | Hiring Outcome Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main > div { padding-top: 1.2rem; }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e6e6e6;
        border-radius: 10px;
        padding: 12px 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .placemux-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #1f2a44;
        margin-bottom: 0;
    }
    .placemux-subheader {
        font-size: 1.0rem;
        color: #6b7280;
        margin-top: 0;
    }
    .pass-badge {
        background-color: #16a34a;
        color: white;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------
st.markdown('<p class="placemux-header">📊 PlaceMux – Hiring Outcome Dashboard</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="placemux-subheader">Trust Layer Integration &amp; Dry Run · '
    'Executive hiring analytics for business stakeholders</p>',
    unsafe_allow_html=True,
)
st.divider()


# ----------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------
with st.spinner("Loading hiring dataset..."):
    raw_df = load_data()


# ----------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------
st.sidebar.header("🔎 Filters")

departments = st.sidebar.multiselect(
    "Department", sorted(raw_df["Department"].dropna().unique().tolist())
)
recruiters = st.sidebar.multiselect(
    "Recruiter", sorted(raw_df["Recruiter"].dropna().unique().tolist())
)
job_roles = st.sidebar.multiselect(
    "Job Role", sorted(raw_df["Job Role"].dropna().unique().tolist())
)
statuses = st.sidebar.multiselect(
    "Status", sorted(raw_df["Status"].dropna().unique().tolist())
)

min_date = raw_df["Application Date"].min()
max_date = raw_df["Application Date"].max()
date_range = st.sidebar.date_input(
    "Application Date Range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date(),
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "PlaceMux Phase 2 · Task 15 · Week 4\n\n"
    "Trust Layer Integration & Dry Run build."
)

filtered_df = apply_filters(
    raw_df,
    departments=departments,
    recruiters=recruiters,
    job_roles=job_roles,
    statuses=statuses,
    date_range=date_range if isinstance(date_range, tuple) else None,
)

if filtered_df.empty:
    st.warning("No records match the selected filters. Showing full dataset instead.")
    filtered_df = raw_df


# ----------------------------------------------------------------------
# Tabs
# ----------------------------------------------------------------------
tab_overview, tab_charts, tab_trust, tab_dryrun, tab_export = st.tabs(
    ["📌 Executive Overview", "📈 Analytics & Charts", "🛡️ Trust Layer",
     "✅ Dry Run Verification", "⬇️ Export Data"]
)


# ------------------------------------------------------------------
# TAB 1 — Executive Overview (KPIs)
# ------------------------------------------------------------------
with tab_overview:
    st.subheader("Executive KPIs")
    kpis = analytics.compute_kpis(filtered_df)

    row1 = st.columns(4)
    row1[0].metric("Total Applications", f"{kpis['total_applications']:,}")
    row1[1].metric("Interviews", f"{kpis['interviews']:,}")
    row1[2].metric("Offers", f"{kpis['offers']:,}")
    row1[3].metric("Offer Accepted", f"{kpis['offer_accepted']:,}")

    row2 = st.columns(4)
    row2[0].metric("Hires", f"{kpis['hires']:,}")
    row2[1].metric("Rejections", f"{kpis['rejections']:,}")
    row2[2].metric("Acceptance Rate", f"{kpis['acceptance_rate']}%")
    row2[3].metric("Hiring Success Rate", f"{kpis['hiring_success_rate']}%")

    st.divider()
    st.subheader("Hiring Funnel Snapshot")
    st.plotly_chart(analytics.hiring_funnel_chart(filtered_df), use_container_width=True)

    with st.expander("📄 Preview Filtered Data"):
        st.dataframe(filtered_df.head(200), use_container_width=True)


# ------------------------------------------------------------------
# TAB 2 — Analytics & Charts
# ------------------------------------------------------------------
with tab_charts:
    st.subheader("Hiring Analytics")

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(analytics.monthly_hiring_trend_chart(filtered_df), use_container_width=True)
    with c2:
        st.plotly_chart(analytics.department_analytics_chart(filtered_df), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(analytics.recruiter_performance_chart(filtered_df), use_container_width=True)
    with c4:
        st.plotly_chart(analytics.hiring_outcome_distribution_chart(filtered_df), use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        st.plotly_chart(analytics.offer_acceptance_trend_chart(filtered_df), use_container_width=True)
    with c6:
        st.plotly_chart(analytics.location_wise_hiring_chart(filtered_df), use_container_width=True)

    c7, c8 = st.columns(2)
    with c7:
        st.plotly_chart(analytics.salary_distribution_chart(filtered_df), use_container_width=True)
    with c8:
        st.plotly_chart(analytics.hiring_success_by_department_chart(filtered_df), use_container_width=True)


# ------------------------------------------------------------------
# TAB 3 — Trust Layer
# ------------------------------------------------------------------
with tab_trust:
    st.subheader("🛡️ Trust Layer — Data Governance & Quality")
    trust_report = trust_layer.run_trust_layer(filtered_df)

    tc1, tc2, tc3 = st.columns(3)
    tc1.metric("Missing Values", f"{trust_report['missing_values']:,}")
    tc2.metric("Duplicate Records", f"{trust_report['duplicate_records']:,}")
    tc3.metric("Data Completeness", f"{trust_report['data_completeness']}%")

    tc4, tc5 = st.columns(2)
    tc4.metric("Data Quality Score", f"{trust_report['data_quality_score']}%")
    tc5.metric("Trust Score", f"{trust_report['trust_score']}%")

    st.markdown("**Data Completeness**")
    st.progress(min(int(trust_report["data_completeness"]), 100))

    st.markdown("**Data Quality Score**")
    st.progress(min(int(trust_report["data_quality_score"]), 100))

    st.markdown("**Trust Score**")
    st.progress(min(int(trust_report["trust_score"]), 100))

    st.divider()
    result = trust_report["validation_result"]
    if result == "PASSED":
        st.success(
            f"✅ Validation Result: **{result}** "
            f"(Trust Score {trust_report['trust_score']}% ≥ threshold {trust_report['threshold']}%)"
        )
    else:
        st.error(
            f"❌ Validation Result: **{result}** "
            f"(Trust Score {trust_report['trust_score']}% < threshold {trust_report['threshold']}%)"
        )


# ------------------------------------------------------------------
# TAB 4 — Dry Run Verification
# ------------------------------------------------------------------
with tab_dryrun:
    st.subheader("✅ Dry Run Verification")
    st.caption("End-to-end self-check of the data pipeline, dashboard, filters, and export routines.")

    dry_run_result = verification.run_dry_run(filtered_df)
    checks = dry_run_result["checks"]
    logs = dry_run_result["logs"]

    cols = st.columns(3)
    for i, (check_name, result) in enumerate(checks.items()):
        with cols[i % 3]:
            badge = "🟢 PASS" if result == "PASS" else "🔴 FAIL"
            st.metric(check_name, badge)

    all_passed = all(v == "PASS" for v in checks.values())
    st.divider()
    if all_passed:
        st.success("🎉 All Dry Run checks completed successfully — system verified and production-ready.")
    else:
        st.warning("⚠️ One or more Dry Run checks failed. Review the execution logs below.")

    with st.expander("🧾 Execution Logs", expanded=True):
        st.code("\n".join(logs), language="text")


# ------------------------------------------------------------------
# TAB 5 — Export
# ------------------------------------------------------------------
with tab_export:
    st.subheader("⬇️ Export Filtered Data")
    st.caption(f"Currently filtered dataset contains **{len(filtered_df):,}** records.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.download_button(
            label="Download as CSV",
            data=to_csv_bytes(filtered_df),
            file_name="placemux_hiring_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_b:
        st.download_button(
            label="Download as Excel (.xlsx)",
            data=to_excel_bytes(filtered_df),
            file_name="placemux_hiring_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.divider()
    st.markdown("**Preview**")
    st.dataframe(filtered_df.head(100), use_container_width=True)

st.divider()
st.caption("PlaceMux Hiring Outcome Dashboard · Phase 2 · Task 15 · Built with Streamlit, Pandas, NumPy & Plotly.")
