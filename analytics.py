"""
analytics.py
------------
Business-logic layer for the PlaceMux Hiring Outcome Dashboard.

Contains:
  - KPI computation functions
  - Plotly chart-builder functions for every visualization on the dashboard

Keeping this logic separate from app.py keeps the Streamlit layer thin
and makes the analytics independently testable / reusable.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils import safe_divide

PIPELINE_ORDER = ["Applied", "Interview", "Offer", "Offer Accepted", "Hired"]
COLOR_SEQUENCE = px.colors.qualitative.Set2


# ----------------------------------------------------------------------
# KPI computation
# ----------------------------------------------------------------------

def compute_kpis(df: pd.DataFrame) -> dict:
    """
    Compute the full set of executive KPIs for the current (filtered) dataset.

    Definitions
    -----------
    - Total Applications : every record in the dataset (all candidates applied)
    - Interviews         : candidates who reached Interview stage or beyond
    - Offers              : candidates who reached Offer stage or beyond
    - Offer Accepted      : candidates whose 'Offer Accepted' flag is Yes
    - Hires               : candidates with Status == 'Hired'
    - Rejections          : candidates with Status == 'Rejected'
    - Acceptance Rate     : Offer Accepted / Offers
    - Hiring Success Rate : Hires / Total Applications
    """
    total_applications = len(df)
    interviews = df["Interview Date"].notna().sum()
    offers = df["Offer Date"].notna().sum()
    offer_accepted = (df["Offer Accepted"] == "Yes").sum()
    hires = (df["Status"] == "Hired").sum()
    rejections = (df["Status"] == "Rejected").sum()

    acceptance_rate = safe_divide(offer_accepted, offers) * 100
    hiring_success_rate = safe_divide(hires, total_applications) * 100

    return {
        "total_applications": total_applications,
        "interviews": int(interviews),
        "offers": int(offers),
        "offer_accepted": int(offer_accepted),
        "hires": int(hires),
        "rejections": int(rejections),
        "acceptance_rate": round(acceptance_rate, 2),
        "hiring_success_rate": round(hiring_success_rate, 2),
    }


# ----------------------------------------------------------------------
# Chart builders - each returns a ready-to-render Plotly figure
# ----------------------------------------------------------------------

def hiring_funnel_chart(df: pd.DataFrame) -> go.Figure:
    """Funnel chart showing candidate drop-off across each pipeline stage."""
    counts = [
        len(df),
        df["Interview Date"].notna().sum(),
        df["Offer Date"].notna().sum(),
        (df["Offer Accepted"] == "Yes").sum(),
        (df["Status"] == "Hired").sum(),
    ]
    fig = go.Figure(go.Funnel(
        y=PIPELINE_ORDER,
        x=counts,
        textinfo="value+percent initial",
        marker={"color": COLOR_SEQUENCE[:len(PIPELINE_ORDER)]},
    ))
    fig.update_layout(title="Hiring Funnel", margin=dict(t=60, b=20))
    return fig


def monthly_hiring_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Line chart of monthly hires over time based on Joining Date."""
    hired = df[df["Status"] == "Hired"].dropna(subset=["Joining Date"]).copy()
    if hired.empty:
        return go.Figure().update_layout(title="Monthly Hiring Trend (no hires in selection)")

    hired["Month"] = hired["Joining Date"].dt.to_period("M").dt.to_timestamp()
    trend = hired.groupby("Month").size().reset_index(name="Hires")
    fig = px.line(trend, x="Month", y="Hires", markers=True,
                  title="Monthly Hiring Trend", color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(margin=dict(t=60, b=20))
    return fig


def department_analytics_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing applications and hires per department."""
    apps = df.groupby("Department").size().rename("Applications")
    hires = df[df["Status"] == "Hired"].groupby("Department").size().rename("Hires")
    merged = pd.concat([apps, hires], axis=1).fillna(0).reset_index()
    fig = px.bar(merged, x="Department", y=["Applications", "Hires"], barmode="group",
                 title="Department Analytics", color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(margin=dict(t=60, b=20), xaxis_tickangle=-30)
    return fig


def recruiter_performance_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart ranking recruiters by number of successful hires."""
    perf = df[df["Status"] == "Hired"].groupby("Recruiter").size().reset_index(name="Hires")
    perf = perf.sort_values("Hires", ascending=True)
    fig = px.bar(perf, x="Hires", y="Recruiter", orientation="h",
                 title="Recruiter Performance (Hires)", color="Hires",
                 color_continuous_scale="Tealgrn")
    fig.update_layout(margin=dict(t=60, b=20))
    return fig


def hiring_outcome_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """Pie chart showing distribution of final hiring outcomes."""
    dist = df["Hiring Outcome"].value_counts().reset_index()
    dist.columns = ["Hiring Outcome", "Count"]
    fig = px.pie(dist, names="Hiring Outcome", values="Count", hole=0.45,
                 title="Hiring Outcome Distribution", color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(margin=dict(t=60, b=20))
    return fig


def offer_acceptance_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Line chart of monthly offer-acceptance rate."""
    offered = df.dropna(subset=["Offer Date"]).copy()
    if offered.empty:
        return go.Figure().update_layout(title="Offer Acceptance Trend (no offers in selection)")

    offered["Month"] = offered["Offer Date"].dt.to_period("M").dt.to_timestamp()
    grouped = offered.groupby("Month").agg(
        Offers=("Offer Accepted", "size"),
        Accepted=("Offer Accepted", lambda s: (s == "Yes").sum()),
    ).reset_index()
    grouped["Acceptance Rate (%)"] = (grouped["Accepted"] / grouped["Offers"] * 100).round(2)

    fig = px.line(grouped, x="Month", y="Acceptance Rate (%)", markers=True,
                  title="Offer Acceptance Trend", color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(margin=dict(t=60, b=20), yaxis_range=[0, 100])
    return fig


def location_wise_hiring_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart of hires by location."""
    loc = df[df["Status"] == "Hired"].groupby("Location").size().reset_index(name="Hires")
    loc = loc.sort_values("Hires", ascending=False)
    fig = px.bar(loc, x="Location", y="Hires", title="Location-wise Hiring",
                 color="Hires", color_continuous_scale="Blues")
    fig.update_layout(margin=dict(t=60, b=20), xaxis_tickangle=-30)
    return fig


def salary_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """Histogram of salary distribution for hired candidates."""
    hired = df[df["Status"] == "Hired"]
    fig = px.histogram(hired, x="Salary", nbins=40, title="Salary Distribution (Hired Candidates)",
                        color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(margin=dict(t=60, b=20), bargap=0.05)
    return fig


def hiring_success_by_department_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart of hiring success rate (%) per department."""
    total = df.groupby("Department").size().rename("Total")
    hired = df[df["Status"] == "Hired"].groupby("Department").size().rename("Hired")
    merged = pd.concat([total, hired], axis=1).fillna(0)
    merged["Success Rate (%)"] = (merged["Hired"] / merged["Total"] * 100).round(2)
    merged = merged.reset_index().sort_values("Success Rate (%)", ascending=False)

    fig = px.bar(merged, x="Department", y="Success Rate (%)",
                 title="Hiring Success Rate by Department",
                 color="Success Rate (%)", color_continuous_scale="Sunset")
    fig.update_layout(margin=dict(t=60, b=20), xaxis_tickangle=-30, yaxis_range=[0, 100])
    return fig
