"""
data_generator.py
------------------
Generates a realistic synthetic hiring dataset for the PlaceMux
Hiring Outcome Dashboard.

The generator builds a full recruitment funnel:
    Applied -> Interview -> Offer -> Offer Accepted -> Hired
with realistic drop-off / rejection at every stage, and an
offer-acceptance rate constrained to a realistic 70-90% band.

Running this module directly will (re)build the CSV dataset on disk.
"""

import os
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------
# Static reference data used to build realistic categorical values
# ----------------------------------------------------------------------

DEPARTMENTS = [
    "Engineering", "Sales", "Marketing", "Human Resources",
    "Finance", "Operations", "Customer Support", "Product",
    "Design", "Data Science",
]

RECRUITERS = [
    "Ananya Sharma", "Rohit Verma", "Priya Nair", "Karan Mehta",
    "Simran Kaur", "Arjun Rao", "Neha Gupta", "Vikram Singh",
    "Divya Iyer", "Sanjay Kapoor",
]

JOB_ROLES = {
    "Engineering": ["Software Engineer", "Backend Developer", "Frontend Developer", "DevOps Engineer", "QA Engineer"],
    "Sales": ["Sales Executive", "Account Manager", "Business Development Executive"],
    "Marketing": ["Marketing Executive", "SEO Specialist", "Content Strategist"],
    "Human Resources": ["HR Executive", "Talent Acquisition Specialist", "HR Generalist"],
    "Finance": ["Financial Analyst", "Accountant", "Finance Manager"],
    "Operations": ["Operations Executive", "Supply Chain Analyst", "Process Associate"],
    "Customer Support": ["Support Executive", "Customer Success Manager"],
    "Product": ["Product Manager", "Product Analyst", "Business Analyst"],
    "Design": ["UI/UX Designer", "Graphic Designer", "Product Designer"],
    "Data Science": ["Data Scientist", "Data Analyst", "ML Engineer"],
}

LOCATIONS = [
    "Bengaluru", "Mumbai", "Delhi NCR", "Hyderabad", "Pune",
    "Chennai", "Ludhiana", "Chandigarh", "Ahmedabad", "Kolkata",
]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Ishaan", "Kabir", "Reyansh", "Vihaan",
    "Arjun", "Sai", "Rohan", "Aisha", "Ananya", "Diya", "Ira", "Kavya",
    "Myra", "Navya", "Riya", "Saanvi", "Zara", "Rahul", "Amit", "Neeraj",
    "Pooja", "Sneha", "Meera", "Tanvi", "Yash", "Nikhil", "Varun",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Kumar", "Singh", "Nair", "Rao", "Iyer",
    "Kapoor", "Mehta", "Chopra", "Bose", "Reddy", "Das", "Joshi", "Malhotra",
    "Pillai", "Agarwal", "Bhatt", "Menon",
]

STATUS_ORDER = ["Applied", "Interview", "Offer", "Offer Accepted", "Hired"]

RNG_SEED = 42


def _random_dates(start, end, size, rng):
    """Generate `size` random dates (as pandas Timestamps) between start and end."""
    start_u = start.value // 10 ** 9
    end_u = end.value // 10 ** 9
    return pd.to_datetime(rng.randint(start_u, end_u, size=size), unit="s")


def _salary_for_role(role, experience, rng):
    """Return a realistic salary (INR per annum, in lakhs equivalent scaled to a number)
    based on job role seniority and years of experience."""
    base = {
        "Software Engineer": 8, "Backend Developer": 9, "Frontend Developer": 8.5,
        "DevOps Engineer": 10, "QA Engineer": 6.5, "Sales Executive": 5,
        "Account Manager": 7, "Business Development Executive": 5.5,
        "Marketing Executive": 5.5, "SEO Specialist": 5, "Content Strategist": 6,
        "HR Executive": 5, "Talent Acquisition Specialist": 6, "HR Generalist": 5.5,
        "Financial Analyst": 7.5, "Accountant": 5, "Finance Manager": 12,
        "Operations Executive": 5, "Supply Chain Analyst": 6.5, "Process Associate": 4.5,
        "Support Executive": 4, "Customer Success Manager": 7,
        "Product Manager": 18, "Product Analyst": 8, "Business Analyst": 8.5,
        "UI/UX Designer": 7, "Graphic Designer": 5, "Product Designer": 9,
        "Data Scientist": 14, "Data Analyst": 7.5, "ML Engineer": 15,
    }.get(role, 6)
    growth = 1 + (experience * 0.08)
    noise = rng.uniform(0.85, 1.2)
    salary_lpa = base * growth * noise
    return round(salary_lpa * 100000, -3)  # convert lakhs to absolute rupees, rounded


def generate_dataset(path="data/hiring_dataset.csv", n_records=30000, seed=RNG_SEED):
    """
    Build a synthetic, realistic hiring funnel dataset and persist it as CSV.

    Parameters
    ----------
    path : str
        Destination CSV file path.
    n_records : int
        Number of candidate records to generate.
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    pandas.DataFrame
        The generated dataset (also written to disk).
    """
    rng = np.random.RandomState(seed)

    departments = rng.choice(DEPARTMENTS, size=n_records)
    recruiters = rng.choice(RECRUITERS, size=n_records)
    job_roles = np.array([rng.choice(JOB_ROLES[d]) for d in departments])
    locations = rng.choice(LOCATIONS, size=n_records)
    experience = rng.randint(0, 16, size=n_records)

    first = rng.choice(FIRST_NAMES, size=n_records)
    last = rng.choice(LAST_NAMES, size=n_records)
    candidate_names = [f"{f} {l}" for f, l in zip(first, last)]
    candidate_ids = [f"CAND-{100000 + i}" for i in range(n_records)]

    app_start = pd.Timestamp("2024-01-01")
    app_end = pd.Timestamp("2026-06-30")
    application_dates = _random_dates(app_start, app_end, n_records, rng)

    # ------------------------------------------------------------------
    # Funnel progression probabilities (drives realistic drop-off)
    # ------------------------------------------------------------------
    reaches_interview = rng.rand(n_records) < 0.62          # 62% get interviewed
    reaches_offer = reaches_interview & (rng.rand(n_records) < 0.52)   # of those, 52% get an offer
    # Acceptance rate randomly varies per-record within a realistic 70-90% band
    acceptance_threshold = rng.uniform(0.70, 0.90, size=n_records)
    accepts_offer = reaches_offer & (rng.rand(n_records) < acceptance_threshold)
    reaches_hired = accepts_offer & (rng.rand(n_records) < 0.93)      # small further drop-off before joining

    # Furthest pipeline stage each candidate has reached (0=Applied .. 4=Hired)
    stage_reached = np.zeros(n_records, dtype=int)
    stage_reached[reaches_interview] = 1
    stage_reached[reaches_offer] = 2
    stage_reached[accepts_offer] = 3
    stage_reached[reaches_hired] = 4
    stage_names = np.array(["Applied", "Interview", "Offer", "Offer Accepted", "Hired"])

    # A candidate's process is considered "settled" (i.e. concluded, one way or
    # another) once enough time has passed since they applied. Candidates who
    # applied very recently and have not yet been hired are still genuinely
    # "in process" and remain shown at their current pipeline stage.
    reference_date = application_dates.max()
    days_since_application = (reference_date - application_dates).days
    settled = days_since_application > 45

    # Final displayed Status:
    #   - Hired candidates always show "Hired"
    #   - Non-hired candidates whose process has settled show "Rejected"
    #     (they fell out of the pipeline at whatever stage they reached)
    #   - Non-hired candidates still within the settling window show their
    #     current in-flight stage (Applied / Interview / Offer / Offer Accepted)
    statuses = stage_names[stage_reached]
    settled_not_hired = settled & (~reaches_hired)
    statuses = np.where(settled_not_hired, "Rejected", statuses)

    offer_accepted_flag = np.where(accepts_offer, "Yes", "No")

    hiring_outcome = np.where(
        reaches_hired, "Hired",
        np.where(settled_not_hired, "Rejected", "In Process")
    )

    # ------------------------------------------------------------------
    # Stage dates - only populated when the candidate actually reached that stage
    # ------------------------------------------------------------------
    interview_gap = rng.randint(5, 21, size=n_records)
    offer_gap = rng.randint(5, 16, size=n_records)
    joining_gap = rng.randint(15, 46, size=n_records)

    interview_dates = application_dates + pd.to_timedelta(interview_gap, unit="D")
    offer_dates = interview_dates + pd.to_timedelta(offer_gap, unit="D")
    joining_dates = offer_dates + pd.to_timedelta(joining_gap, unit="D")

    interview_dates = pd.Series(interview_dates).where(reaches_interview, pd.NaT)
    offer_dates = pd.Series(offer_dates).where(reaches_offer, pd.NaT)
    joining_dates = pd.Series(joining_dates).where(reaches_hired, pd.NaT)

    salaries = np.array([
        _salary_for_role(role, exp, rng) for role, exp in zip(job_roles, experience)
    ])

    df = pd.DataFrame({
        "Candidate ID": candidate_ids,
        "Candidate Name": candidate_names,
        "Department": departments,
        "Recruiter": recruiters,
        "Job Role": job_roles,
        "Application Date": application_dates,
        "Interview Date": interview_dates,
        "Offer Date": offer_dates,
        "Joining Date": joining_dates,
        "Status": statuses,
        "Offer Accepted": offer_accepted_flag,
        "Hiring Outcome": hiring_outcome,
        "Salary": salaries,
        "Location": locations,
        "Experience": experience,
    })

    # A small, realistic amount of missing data / duplicates to make the
    # Trust Layer module meaningful rather than trivially "perfect".
    dup_idx = rng.choice(df.index, size=int(0.004 * n_records), replace=False)
    df = pd.concat([df, df.loc[dup_idx]], ignore_index=True)

    missing_idx = rng.choice(df.index, size=int(0.01 * len(df)), replace=False)
    df.loc[missing_idx, "Recruiter"] = np.nan

    missing_idx2 = rng.choice(df.index, size=int(0.006 * len(df)), replace=False)
    df.loc[missing_idx2, "Location"] = np.nan

    os.makedirs(os.path.dirname(path), exist_ok=True) if os.path.dirname(path) else None
    df.to_csv(path, index=False)
    return df


if __name__ == "__main__":
    generate_dataset()
    print("Dataset generated successfully at data/hiring_dataset.csv")
