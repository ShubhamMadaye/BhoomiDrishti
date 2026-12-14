from fastapi import File
import pandas as pd
import numpy as np
from pathlib import Path

rng = np.random.default_rng(26017)

states_districts = {
    "Maharashtra": ["Mumbai", "Pune", "Nashik", "Nagpur", "Thane", "Aurangabad", "Kolhapur", "Nanded"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar", "Gandhinagar"],
    "Karnataka": ["Bengaluru", "Mysuru", "Belagavi", "Mangaluru", "Hubballi", "Kalaburagi"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Kota", "Udaipur", "Ajmer", "Bikaner"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Gwalior", "Ujjain", "Sagar"],
    "Uttar Pradesh": ["Lucknow", "Agra", "Varanasi", "Kanpur", "Prayagraj", "Gorakhpur"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Salem", "Tiruchirappalli"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Rourkela", "Sambalpur"],
    "West Bengal": ["Kolkata", "Siliguri", "Durgapur", "Asansol"],
    "Bihar": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur"],
    "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur"],
}

project_types = [
    "Highway", "Railway", "Metro", "Industrial Corridor",
    "Irrigation", "Airport", "Expressway", "Power Transmission"
]

reasons = ["Legal Dispute", "Compensation Delay", "Approval Delay", "Possession Delay", "Documentation Delay"]

rows = []

for i in range(1, 1000):
    state = rng.choice(list(states_districts.keys()))
    district = rng.choice(states_districts[state])
    ptype = rng.choice(project_types, p=[0.22, 0.17, 0.14, 0.12, 0.12, 0.07, 0.10, 0.06])

    # Project scale
    land_area = round(float(rng.lognormal(mean=4.8, sigma=0.75)), 1)
    land_area = float(np.clip(land_area, 35, 650))
    affected_families = int(np.clip(land_area * rng.uniform(1.3, 2.8) + rng.normal(0, 45), 50, 1100))
    land_parcels = int(np.clip(affected_families * rng.uniform(0.55, 0.82) + rng.normal(0, 20), 35, 850))

    # Risk drivers
    ownership_disputes = int(np.clip(rng.poisson(5.5), 0, 28))
    legal_cases = int(np.clip(rng.poisson(2.4 + ownership_disputes * 0.13), 0, 18))
    pending_approvals = int(np.clip(rng.poisson(2.6), 0, 12))
    approval_delay_days = int(np.clip(
        rng.normal(28 + pending_approvals * 13 + legal_cases * 2, 22), 0, 210
    ))

    documentation_completion_pct = round(float(np.clip(
        97 - ownership_disputes * 1.5 - pending_approvals * 2.2 + rng.normal(0, 7), 42, 100
    )), 1)

    compensation_assessed_pct = round(float(np.clip(
        97 - legal_cases * 1.2 + rng.normal(0, 5), 55, 100
    )), 1)

    compensation_disbursed_pct = round(float(np.clip(
        compensation_assessed_pct - rng.uniform(3, 30) - pending_approvals * 1.3 + rng.normal(0, 4),
        25, 99
    )), 1)

    avg_compensation_delay_days = int(np.clip(
        rng.normal(18 + (100 - compensation_disbursed_pct) * 1.15, 15), 2, 180
    ))

    rehabilitation_progress_pct = round(float(np.clip(
        94 - legal_cases * 1.5 - avg_compensation_delay_days * 0.20 + rng.normal(0, 8), 20, 100
    )), 1)

    possession_progress_pct = round(float(np.clip(
        96 - ownership_disputes * 1.5 - avg_compensation_delay_days * 0.22
- pending_approvals * 1.3 + rng.normal(0, 7), 12, 99
    )), 1)

    stakeholder_response_score = round(float(np.clip(
        96 - pending_approvals * 3.0 - legal_cases * 1.1 + rng.normal(0, 8), 25, 99
    )), 1)

    admin_processing_days = int(np.clip(
        rng.normal(65 + pending_approvals * 12 + legal_cases * 3, 25), 25, 280
    ))

    forest_clearance_required = rng.choice(["Yes", "No"], p=[0.28, 0.72])
    if forest_clearance_required == "Yes":
        admin_processing_days += int(rng.integers(15, 65))

    grievances_count = int(np.clip(
        rng.poisson(12 + ownership_disputes * 1.1 + legal_cases * 1.8), 0, 100
    ))

    survey_completion_pct = round(float(np.clip(
        98 - ownership_disputes * 1.0 - legal_cases * 0.7 + rng.normal(0, 6), 40, 100
    )), 1)

    days_since_last_action = int(np.clip(
        rng.normal(15 + pending_approvals * 4 + legal_cases * 2, 12), 1, 120
    ))

    # Overall project progress
    project_progress_pct = round(float(np.clip(
        0.28 * documentation_completion_pct
        + 0.18 * compensation_disbursed_pct
        + 0.18 * rehabilitation_progress_pct
        + 0.22 * possession_progress_pct
        + 0.14 * survey_completion_pct
        + rng.normal(0, 3), 15, 98
    )), 1)

    expected_completion_days = int(rng.integers(360, 1050))

    # Synthetic delay model: intentionally correlated with the PS's important variables.
    risk_signal = (
        0.035 * ownership_disputes
        + 0.075 * legal_cases
        + 0.055 * pending_approvals
        + 0.010 * approval_delay_days
        + 0.010 * avg_compensation_delay_days
        + 0.018 * (100 - compensation_disbursed_pct)
        + 0.016 * (100 - rehabilitation_progress_pct)
        + 0.020 * (100 - possession_progress_pct)
        + 0.010 * (100 - stakeholder_response_score)
        + 0.006 * grievances_count
        + 0.007 * days_since_last_action
        + 0.010 * (100 - documentation_completion_pct)
        + 0.006 * (100 - survey_completion_pct)
        + rng.normal(0, 1.8)
    )

    # Convert signal into realistic delay days.
    delay_days = int(np.clip(
        8 + risk_signal * 14 + rng.normal(0, 18),
        0, 520
    ))
    actual_completion_days = expected_completion_days + delay_days
    delayed = int(delay_days >= 30)

    # Risk level uses a separate thresholded score, so it is not identical to delayed.
    risk_score = risk_signal
    if risk_score >= 15:
        risk_level = "High"
    elif risk_score >= 9:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # Make the primary reason reflect the strongest observed driver.
    reason_scores = {
        "Legal Dispute": legal_cases * 1.7 + ownership_disputes * 0.35,
        "Compensation Delay": avg_compensation_delay_days * 0.9 + (100 - compensation_disbursed_pct) * 0.25,
        "Approval Delay": approval_delay_days * 0.9 + pending_approvals * 4.0,
        "Possession Delay": (100 - possession_progress_pct) * 0.8 + days_since_last_action * 0.15,
        "Documentation Delay": (100 - documentation_completion_pct) * 0.8 + (100 - survey_completion_pct) * 0.35,
    }
    primary_delay_reason = max(reason_scores, key=reason_scores.get)

    # Project IDs use a state abbreviation-like code.
    state_code = {
        "Maharashtra": "MH", "Gujarat": "GJ", "Karnataka": "KA",
        "Rajasthan": "RJ", "Madhya Pradesh": "MP", "Uttar Pradesh": "UP",
        "Tamil Nadu": "TN", "Telangana": "TG", "Odisha": "OD",
        "West Bengal": "WB", "Bihar": "BR", "Kerala": "KL"
    }[state]

    rows.append([
        f"LA-{state_code}-{i:03d}", state, district, ptype,
        land_area, affected_families, land_parcels, ownership_disputes,
        legal_cases, pending_approvals, approval_delay_days,
        documentation_completion_pct, compensation_assessed_pct,
        compensation_disbursed_pct, avg_compensation_delay_days,
        rehabilitation_progress_pct, possession_progress_pct,
        stakeholder_response_score, admin_processing_days,
        forest_clearance_required, grievances_count, survey_completion_pct,
        days_since_last_action, project_progress_pct,
        expected_completion_days, actual_completion_days, delay_days,
        delayed, risk_level, primary_delay_reason
    ])

columns = [
    "project_id", "state", "district", "project_type", "land_area_hectares",
    "affected_families", "land_parcels", "ownership_disputes", "legal_cases",
    "pending_approvals", "approval_delay_days", "documentation_completion_pct",
    "compensation_assessed_pct", "compensation_disbursed_pct",
    "avg_compensation_delay_days", "rehabilitation_progress_pct",
    "possession_progress_pct", "stakeholder_response_score",
    "admin_processing_days", "forest_clearance_required", "grievances_count",
    "survey_completion_pct", "days_since_last_action", "project_progress_pct",
    "expected_completion_days", "actual_completion_days", "delay_days",
    "delayed", "risk_level", "primary_delay_reason"
]

df = pd.DataFrame(rows, columns=columns)
print(f"Records generated: {len(df)}")
print(df.head())

#save as csv file
csv_file = "land_acquisition_data.csv"
df.to_csv(csv_file, index=False)
print(f"CSV file saved as {csv_file}")