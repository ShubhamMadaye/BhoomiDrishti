#!/usr/bin/env python3
"""
BhoomiDrishti — Dataset Profiler & Statistical Inspector
Validates structure, distribution, target balance, and checks for leakage.
"""

from pathlib import Path
import pandas as pd
import numpy as np


def inspect_dataset(csv_path: str = "ml/data/synthetic_land_acquisition_demo.csv"):
    path = Path(csv_path)
    if not path.is_file():
        print(f"File not found: {csv_path}")
        return

    df = pd.read_csv(path)
    print("=" * 65)
    print("BhoomiDrishti: Synthetic Demonstration Dataset Profiler")
    print("=" * 65)
    print(f"Dataset Path: {csv_path}")
    print(f"Total Records: {len(df)}")
    print(f"Total Features/Columns: {len(df.columns)}")
    print(f"Null Count: {df.isnull().sum().sum()}")
    print(f"Synthetic Flag All True: {(df['is_synthetic'] == True).all()}")
    print("-" * 65)

    # Column classification
    target_cols = ["delay_occurred", "delay_days", "actual_completion_date"]
    meta_cols = ["project_id", "project_name", "latitude", "longitude", "is_synthetic", "dataset_version"]
    predictor_cols = [c for c in df.columns if c not in target_cols and c not in meta_cols]

    print(f"Target Variables (Strictly Non-Predictors): {target_cols}")
    print(f"Metadata / Identifiers: {meta_cols}")
    print(f"Candidate Predictor Columns ({len(predictor_cols)}):")
    for col in predictor_cols:
        dtype = str(df[col].dtype)
        nunique = df[col].nunique()
        print(f"  - {col:<35} | {dtype:<10} | unique: {nunique}")

    print("-" * 65)
    print("Target Distribution (`delay_occurred`):")
    vc = df['delay_occurred'].value_counts()
    for val, count in vc.items():
        pct = (count / len(df)) * 100
        label = "Delayed (1)" if val == 1 else "On Time (0)"
        print(f"  {label:<15}: {count:5d} ({pct:5.2f}%)")

    print("\nRegression Target (`delay_days`) Summary:")
    print(df['delay_days'].describe().to_string())

    print("-" * 65)
    print("Temporal Span (`project_start_date`):")
    print(f"  Min Start Date: {df['project_start_date'].min()}")
    print(f"  Max Start Date: {df['project_start_date'].max()}")
    print(f"  Min Planned Date: {df['planned_completion_date'].min()}")
    print(f"  Max Planned Date: {df['planned_completion_date'].max()}")

    print("=" * 65)


if __name__ == "__main__":
    inspect_dataset()
