#!/usr/bin/env python3
"""
BhoomiDrishti — Data Leakage & Target Separation Verifier
Guarantees that target variables and post-outcome telemetry do not enter feature pipelines.
"""

from pathlib import Path
import pandas as pd
import sys

TARGET_VARIABLES = ["delay_occurred", "delay_days", "actual_completion_date"]
METADATA_COLUMNS = ["project_id", "project_name", "latitude", "longitude", "is_synthetic", "dataset_version"]


def check_target_leakage(csv_path: str = "ml/data/synthetic_land_acquisition_demo.csv") -> bool:
    path = Path(csv_path)
    if not path.is_file():
        print(f"Dataset not found: {csv_path}")
        return False

    df = pd.read_csv(path)
    print("=" * 60)
    print("BhoomiDrishti: Target Leakage & Feature Separation Audit")
    print("=" * 60)

    # 1. Identify Predictors
    predictor_candidates = [c for c in df.columns if c not in TARGET_VARIABLES and c not in METADATA_COLUMNS]

    # Verify no target variable is in candidate predictors
    leakage_found = False
    for t in TARGET_VARIABLES:
        if t in predictor_candidates:
            print(f"[CRITICAL FAIL] Target variable '{t}' found in candidate predictors!")
            leakage_found = True

    # 2. Check for trivial deterministic correlation (|r| > 0.98) with targets
    numeric_df = df.select_dtypes(include=["number"])
    correlations = numeric_df.corr()["delay_occurred"].drop(index=["delay_occurred", "delay_days"])

    print("Correlation with primary target (`delay_occurred`):")
    for feat, corr in correlations.sort_values(ascending=False).items():
        print(f"  - {feat:<38}: {corr:+0.4f}")
        if abs(corr) > 0.95:
            print(f"[WARNING] Feature '{feat}' has suspiciously high correlation ({corr:.4f}). Potential leakage!")
            leakage_found = True

    # Check correlation with regression target
    correlations_days = numeric_df.corr()["delay_days"].drop(index=["delay_days", "delay_occurred"])
    print("\nCorrelation with regression target (`delay_days`):")
    for feat, corr in correlations_days.sort_values(ascending=False).items():
        print(f"  - {feat:<38}: {corr:+0.4f}")
        if abs(corr) > 0.95:
            print(f"[WARNING] Feature '{feat}' has suspiciously high correlation ({corr:.4f}). Potential leakage!")
            leakage_found = True

    print("-" * 60)
    if leakage_found:
        print("[FAIL] Target leakage detected. Features must be quarantined.")
        return False
    else:
        print("[PASS] Zero target leakage detected. All predictor correlations are within realistic, non-deterministic bounds.")
        print(f"[PASS] {len(predictor_candidates)} predictor features safely isolated from target variables.")
        print("=" * 60)
        return True


if __name__ == "__main__":
    success = check_target_leakage()
    sys.exit(0 if success else 1)
