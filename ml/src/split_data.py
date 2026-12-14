#!/usr/bin/env python3
"""
BhoomiDrishti — Temporal Data Partitioning
Splits demonstration data chronologically to ensure honest, leakage-free evaluation.
"""

from pathlib import Path
from typing import Tuple
import pandas as pd
import numpy as np


def split_temporal(
    csv_path: str = "ml/data/synthetic_land_acquisition_demo.csv",
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Sorts chronologically by `project_start_date` and splits into Train, Val, and Test.
    """
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found at {csv_path}")

    df = pd.read_csv(path)
    # Ensure chronological order
    df["start_dt"] = pd.to_datetime(df["project_start_date"])
    df = df.sort_values(by=["start_dt", "project_id"]).reset_index(drop=True)
    df = df.drop(columns=["start_dt"])

    n = len(df)
    train_end = int(n * train_ratio)
    val_end = int(n * (train_ratio + val_ratio))

    train_df = df.iloc[:train_end].copy().reset_index(drop=True)
    val_df = df.iloc[train_end:val_end].copy().reset_index(drop=True)
    test_df = df.iloc[val_end:].copy().reset_index(drop=True)

    print("=" * 60)
    print("BhoomiDrishti: Temporal Data Partitioning Summary")
    print("=" * 60)
    print(f"Total Dataset Size: {n}")
    print(f"Train Set : {len(train_df)} rows ({len(train_df)/n*100:.1f}%) | "
          f"Dates: {train_df['project_start_date'].min()} to {train_df['project_start_date'].max()} | "
          f"Delay Rate: {train_df['delay_occurred'].mean()*100:.1f}%")
    print(f"Val Set   : {len(val_df)} rows ({len(val_df)/n*100:.1f}%) | "
          f"Dates: {val_df['project_start_date'].min()} to {val_df['project_start_date'].max()} | "
          f"Delay Rate: {val_df['delay_occurred'].mean()*100:.1f}%")
    print(f"Test Set  : {len(test_df)} rows ({len(test_df)/n*100:.1f}%) | "
          f"Dates: {test_df['project_start_date'].min()} to {test_df['project_start_date'].max()} | "
          f"Delay Rate: {test_df['delay_occurred'].mean()*100:.1f}%")
    print("=" * 60)

    return train_df, val_df, test_df


if __name__ == "__main__":
    split_temporal()
