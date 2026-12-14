#!/usr/bin/env python3
"""
BhoomiDrishti — Data Validation Suite
Checks schema compliance, valid ranges, categorical consistency, and null values.
"""

from pathlib import Path
import pandas as pd
import sys

REQUIRED_COLUMNS = [
    "project_id", "project_name", "project_type", "state", "district",
    "land_area_ha", "affected_families", "latitude", "longitude",
    "current_stage", "notification_status", "documentation_completion_pct",
    "approval_status", "approval_delay_days", "compensation_status",
    "compensation_progress_pct", "legal_dispute_count", "legal_dispute_status",
    "possession_status", "rehabilitation_progress_pct",
    "stakeholder_responsiveness_score", "historical_authority_performance_score",
    "project_start_date", "planned_completion_date", "actual_completion_date",
    "delay_days", "delay_occurred", "is_synthetic", "dataset_version"
]


def validate_dataset(csv_path: str = "ml/data/synthetic_land_acquisition_demo.csv") -> bool:
    path = Path(csv_path)
    if not path.is_file():
        print(f"[ERROR] File does not exist: {csv_path}")
        return False

    df = pd.read_csv(path)
    errors = []

    # 1. Column Presence Check
    missing_cols = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")

    # 2. Null Checks
    null_counts = df.isnull().sum()
    if null_counts.sum() > 0:
        errors.append(f"Found null values: {null_counts[null_counts > 0].to_dict()}")

    # 3. Numeric Range Validation
    if not (df["documentation_completion_pct"].between(0.0, 100.0)).all():
        errors.append("documentation_completion_pct has values outside [0, 100]")

    if not (df["compensation_progress_pct"].between(0.0, 100.0)).all():
        errors.append("compensation_progress_pct has values outside [0, 100]")

    if not (df["rehabilitation_progress_pct"].between(0.0, 100.0)).all():
        errors.append("rehabilitation_progress_pct has values outside [0, 100]")

    if not (df["stakeholder_responsiveness_score"].between(1.0, 10.0)).all():
        errors.append("stakeholder_responsiveness_score has values outside [1, 10]")

    if not (df["historical_authority_performance_score"].between(1.0, 10.0)).all():
        errors.append("historical_authority_performance_score has values outside [1, 10]")

    if (df["approval_delay_days"] < 0).any():
        errors.append("approval_delay_days contains negative values")

    if (df["legal_dispute_count"] < 0).any():
        errors.append("legal_dispute_count contains negative values")

    # 4. Target Validity Check
    if not set(df["delay_occurred"].unique()).issubset({0, 1}):
        errors.append("delay_occurred contains values other than 0 and 1")

    if (df["delay_days"] < 0).any():
        errors.append("delay_days contains negative values")

    # 5. Synthetic Flag Check
    if not (df["is_synthetic"] == True).all():
        errors.append("Not all records are flagged as is_synthetic=True")

    # 6. Date Consistency Check
    start_dt = pd.to_datetime(df["project_start_date"])
    plan_dt = pd.to_datetime(df["planned_completion_date"])
    act_dt = pd.to_datetime(df["actual_completion_date"])

    if (plan_dt <= start_dt).any():
        errors.append("Found records where planned_completion_date <= project_start_date")

    if (act_dt < plan_dt).any():
        errors.append("Found records where actual_completion_date < planned_completion_date")

    # Report
    print("=" * 60)
    print("BhoomiDrishti: Automated Data Validation Report")
    print("=" * 60)
    if errors:
        print(f"[FAIL] Data validation failed with {len(errors)} issues:")
        for err in errors:
            print(f"  - {err}")
        return False
    else:
        print(f"[PASS] All {len(df)} records passed schema, range, and logic validation.")
        print(f"[PASS] Data integrity verified: 0 nulls, correct ranges, valid date sequences.")
        print("=" * 60)
        return True


if __name__ == "__main__":
    success = validate_dataset()
    sys.exit(0 if success else 1)
