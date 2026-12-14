#!/usr/bin/env python3
"""
BhoomiDrishti — Synthetic Demonstration Dataset Generator
Problem Statement: SIH26017

CRITICAL GOVERNANCE & DATA HONESTY NOTICE:
- Smart India Hackathon (SIH) has NOT provided an operational dataset for SIH26017.
- This dataset is entirely SYNTHETIC DEMONSTRATION DATA generated for prototype validation,
  ML experimentation, testing, and UI demonstration.
- It MUST NEVER be cited or represented as real government data, official land records, or
  empirical government statistics.
- All simulated relationships reflect demonstration modeling assumptions, NOT empirical causal truths.
- All coordinates are synthetic geometric points within bounding regions.
"""

import os
import random
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

# Fixed seed for deterministic reproducibility across platforms
DEFAULT_RANDOM_SEED = 2026

# Geographic bounding boxes for synthetic demonstration regions (Lat/Lon)
DEMO_REGIONS = [
    {
        "state": "State-North (Demo)",
        "districts": ["Dist-N1 (Demo)", "Dist-N2 (Demo)", "Dist-N3 (Demo)"],
        "lat_range": (28.2, 30.5),
        "lon_range": (76.5, 78.8)
    },
    {
        "state": "State-West (Demo)",
        "districts": ["Dist-W1 (Demo)", "Dist-W2 (Demo)", "Dist-W3 (Demo)"],
        "lat_range": (18.5, 20.8),
        "lon_range": (72.8, 74.9)
    },
    {
        "state": "State-South (Demo)",
        "districts": ["Dist-S1 (Demo)", "Dist-S2 (Demo)", "Dist-S3 (Demo)"],
        "lat_range": (12.2, 14.5),
        "lon_range": (77.0, 79.2)
    },
    {
        "state": "State-East (Demo)",
        "districts": ["Dist-E1 (Demo)", "Dist-E2 (Demo)", "Dist-E3 (Demo)"],
        "lat_range": (22.1, 24.4),
        "lon_range": (85.2, 88.1)
    },
    {
        "state": "State-Central (Demo)",
        "districts": ["Dist-C1 (Demo)", "Dist-C2 (Demo)", "Dist-C3 (Demo)"],
        "lat_range": (21.5, 23.8),
        "lon_range": (78.0, 80.5)
    }
]

PROJECT_TYPES = [
    ("Highway Expansion", 0.35, (50, 600), (30, 450)),
    ("Freight Rail Corridor", 0.20, (100, 1200), (50, 800)),
    ("Metro / Urban Transit", 0.15, (15, 120), (80, 1100)),
    ("Renewable Solar Park", 0.15, (200, 2000), (10, 150)),
    ("Industrial Corridor Hub", 0.15, (150, 1500), (60, 950))
]

LIFECYCLE_STAGES = [
    "Notification",
    "Documentation",
    "Approval",
    "Compensation",
    "Legal",
    "R&R",
    "Possession"
]


def generate_synthetic_dataset(
    num_samples: int = 2500,
    seed: int = DEFAULT_RANDOM_SEED,
    output_dir: str = "ml/data"
) -> pd.DataFrame:
    """
    Generates a reproducible demonstration dataset adhering to SIH26017 variables.
    """
    np.random.seed(seed)
    random.seed(seed)

    records = []
    base_start_date = datetime(2021, 1, 1)
    max_start_offset_days = 1000  # Spread starts from Jan 2021 to late 2023

    print(f"Generating {num_samples} synthetic demonstration records with seed {seed}...")

    for i in range(1, num_samples + 1):
        # 1. Project Identifiers & Metadata
        project_id = f"PRJ-SYNTH-{i:05d}"
        
        region = random.choice(DEMO_REGIONS)
        state_name = region["state"]
        district_name = random.choice(region["districts"])

        ptype_tuple = random.choices(
            PROJECT_TYPES,
            weights=[p[1] for p in PROJECT_TYPES]
        )[0]
        project_type = ptype_tuple[0]
        project_name = f"Demo {project_type} Sector-{i % 99 + 1}"

        # 2. Scope & Physical Metrics
        land_area_ha = round(float(np.random.uniform(ptype_tuple[2][0], ptype_tuple[2][1])), 2)
        affected_families = int(np.random.randint(ptype_tuple[3][0], ptype_tuple[3][1]))

        # 3. Synthetic GIS Coordinates (for map visual validation only)
        lat = round(float(np.random.uniform(region["lat_range"][0], region["lat_range"][1])), 5)
        lon = round(float(np.random.uniform(region["lon_range"][0], region["lon_range"][1])), 5)

        # 4. Lifecycle Stage
        current_stage = random.choice(LIFECYCLE_STAGES)

        # 5. Administrative Factors
        notification_status = random.choices(
            ["Preliminary Issued", "Declaration Published", "Inquiry Ongoing", "Pending Review"],
            weights=[0.35, 0.40, 0.15, 0.10]
        )[0]
        
        # Documentation completion percentage (0 - 100)
        doc_completion_pct = round(float(np.clip(np.random.beta(a=3, b=2) * 100, 5.0, 100.0)), 1)
        
        approval_status = random.choices(
            ["Approved", "Conditionally Approved", "In Review", "Pending Inter-Departmental NOC"],
            weights=[0.40, 0.25, 0.20, 0.15]
        )[0]
        
        # Approval delay days (simulated days beyond scheduled approval SLA)
        if approval_status in ["In Review", "Pending Inter-Departmental NOC"]:
            approval_delay_days = int(np.random.exponential(scale=65) + 15)
        else:
            approval_delay_days = int(np.random.exponential(scale=15))
        approval_delay_days = min(approval_delay_days, 400)

        # 6. Compensation Factors
        compensation_status = random.choices(
            ["Disbursed", "Partial Disbursement", "Disbursement Initiated", "Pending Hearing"],
            weights=[0.30, 0.35, 0.20, 0.15]
        )[0]

        if compensation_status == "Disbursed":
            compensation_progress_pct = round(float(np.random.uniform(85.0, 100.0)), 1)
        elif compensation_status == "Partial Disbursement":
            compensation_progress_pct = round(float(np.random.uniform(30.0, 84.9)), 1)
        else:
            compensation_progress_pct = round(float(np.random.uniform(0.0, 29.9)), 1)

        # 7. Legal Dispute Factors
        legal_dispute_count = int(np.random.choice([0, 1, 2, 3, 4, 6, 8], p=[0.55, 0.20, 0.12, 0.06, 0.04, 0.02, 0.01]))
        if legal_dispute_count > 0:
            legal_dispute_status = random.choices(
                ["Active Stay", "Hearing Scheduled", "Resolved / Quashed"],
                weights=[0.35, 0.40, 0.25]
            )[0]
        else:
            legal_dispute_status = "No Active Dispute"

        # 8. Possession Status
        possession_status = random.choices(
            ["Full Possession", "Joint Inspection Complete", "Partial Handover", "Not Commenced"],
            weights=[0.25, 0.30, 0.25, 0.20]
        )[0]

        # 9. Rehabilitation & Resettlement (R&R)
        rehab_progress_pct = round(float(np.clip(
            (compensation_progress_pct * 0.7) + np.random.normal(10, 15), 0.0, 100.0
        )), 1)

        # 10. Behavioral & Operational Performance Scores (1.0 to 10.0 scale)
        stakeholder_responsiveness = round(float(np.clip(np.random.normal(6.5, 1.8), 1.0, 10.0)), 1)
        historical_authority_performance = round(float(np.clip(np.random.normal(7.0, 1.5), 1.0, 10.0)), 1)

        # 11. Timeline & Dates
        start_offset = int(np.random.uniform(0, max_start_offset_days))
        project_start_date = base_start_date + timedelta(days=start_offset)
        
        # Planned duration in days (scales with land area and project type)
        planned_duration_days = int(365 + (land_area_ha * 0.4) + (affected_families * 0.3) + np.random.normal(60, 30))
        planned_duration_days = max(180, min(planned_duration_days, 1800))
        planned_completion_date = project_start_date + timedelta(days=planned_duration_days)

        # =========================================================================
        # 12. SIMULATED OUTCOME GENERATION (Controlled Probabilistic Latent Score)
        # =========================================================================
        # Latent risk score calculation (Design assumption for demonstration):
        # High approval delays, legal disputes with stay, low compensation, low docs,
        # low responsiveness contribute positively to latent risk.
        z = 0.0

        # Approval friction (+ contribution)
        z += (approval_delay_days / 60.0) * 0.8
        if approval_status == "Pending Inter-Departmental NOC":
            z += 0.9

        # Legal friction (+ contribution)
        z += legal_dispute_count * 0.5
        if legal_dispute_status == "Active Stay":
            z += 1.4

        # Compensation lag (+ risk when progress is low)
        z += ((100.0 - compensation_progress_pct) / 100.0) * 1.1

        # Documentation incompleteness (+ risk)
        z += ((100.0 - doc_completion_pct) / 100.0) * 0.7

        # R&R lag (+ risk)
        z += ((100.0 - rehab_progress_pct) / 100.0) * 0.6

        # Possession friction (+ risk)
        if possession_status == "Not Commenced":
            z += 0.8
        elif possession_status == "Partial Handover":
            z += 0.4

        # Responsiveness & authority mitigation (- risk when high)
        z -= (stakeholder_responsiveness - 5.0) * 0.25
        z -= (historical_authority_performance - 5.0) * 0.30

        # Scale friction
        if land_area_ha > 500:
            z += 0.35
        if affected_families > 400:
            z += 0.40

        # Add Gaussian noise to ensure realistic stochasticity (avoids trivial deterministic formula)
        noise = np.random.normal(0.0, 0.75)
        latent_risk = z + noise

        # Logistic transformation to map to continuous delay probability
        prob_delay = 1.0 / (1.0 + np.exp(-(latent_risk - 1.2)))

        # Binary label threshold (simulated delay occurrence)
        delay_occurred = 1 if (prob_delay > 0.52) else 0

        # Continuous target: delay_days (simulated actual days beyond planned completion)
        if delay_occurred == 1:
            base_delay = 60 + int(prob_delay * 180) + int(approval_delay_days * 0.5)
            delay_days = max(61, int(np.random.normal(base_delay, 35)))
        else:
            delay_days = max(0, int(np.random.exponential(scale=18)))

        # Actual completion date (strictly for outcome tracking / validation)
        actual_completion_date = planned_completion_date + timedelta(days=delay_days)

        # Assemble full record
        records.append({
            # Project Identifiers
            "project_id": project_id,
            "project_name": project_name,
            "project_type": project_type,
            "state": state_name,
            "district": district_name,
            "land_area_ha": land_area_ha,
            "affected_families": affected_families,
            "latitude": lat,
            "longitude": lon,
            "current_stage": current_stage,
            # Administrative Features (Predictors)
            "notification_status": notification_status,
            "documentation_completion_pct": doc_completion_pct,
            "approval_status": approval_status,
            "approval_delay_days": approval_delay_days,
            # Compensation Features (Predictors)
            "compensation_status": compensation_status,
            "compensation_progress_pct": compensation_progress_pct,
            # Legal Features (Predictors)
            "legal_dispute_count": legal_dispute_count,
            "legal_dispute_status": legal_dispute_status,
            # Possession Features (Predictors)
            "possession_status": possession_status,
            # R&R Features (Predictors)
            "rehabilitation_progress_pct": rehab_progress_pct,
            # Operational Scores (Predictors)
            "stakeholder_responsiveness_score": stakeholder_responsiveness,
            "historical_authority_performance_score": historical_authority_performance,
            # Temporal Schedule (Predictors)
            "project_start_date": project_start_date.strftime("%Y-%m-%d"),
            "planned_completion_date": planned_completion_date.strftime("%Y-%m-%d"),
            # Outcomes & Target Variables (STRICTLY NON-PREDICTOR TARGETS)
            "actual_completion_date": actual_completion_date.strftime("%Y-%m-%d"),
            "delay_days": delay_days,
            "delay_occurred": delay_occurred,
            # Synthetic Governance Metadata
            "is_synthetic": True,
            "dataset_version": "v1.0-synthetic-demo"
        })

    df = pd.DataFrame(records)

    # Sort deterministically by project_start_date for clean temporal ordering
    df["start_dt"] = pd.to_datetime(df["project_start_date"])
    df = df.sort_values(by=["start_dt", "project_id"]).reset_index(drop=True)
    df = df.drop(columns=["start_dt"])

    # Output paths
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    csv_file = out_path / "synthetic_land_acquisition_demo.csv"
    df.to_csv(csv_file, index=False)

    print(f"Dataset generation complete!")
    print(f"File saved: {csv_file} ({os.path.getsize(csv_file) / 1024:.1f} KB)")
    print(f"Total Rows: {len(df)}, Total Columns: {len(df.columns)}")
    print(f"Target Distribution (`delay_occurred`): {df['delay_occurred'].value_counts().to_dict()}")
    print(f"Delay Occurrence Rate: {df['delay_occurred'].mean() * 100:.2f}%")
    print(f"Delay Days - Median: {df['delay_days'].median():.1f} days, Max: {df['delay_days'].max()} days")

    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic demonstration data for BhoomiDrishti.")
    parser.add_argument("--num_samples", type=int, default=2500, help="Number of synthetic project records.")
    parser.add_argument("--seed", type=int, default=DEFAULT_RANDOM_SEED, help="Random seed for reproducibility.")
    parser.add_argument("--output_dir", type=str, default="ml/data", help="Output directory path.")
    args = parser.parse_args()

    generate_synthetic_dataset(
        num_samples=args.num_samples,
        seed=args.seed,
        output_dir=args.output_dir
    )
