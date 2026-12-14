#!/usr/bin/env python3
"""
BhoomiDrishti — Preprocessing & Feature Engineering Pipeline
Fits transformers strictly on training partitions to prevent data leakage.
"""

from pathlib import Path
from typing import Tuple, List, Dict, Any
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import joblib

# Target and metadata columns that must NEVER enter features
TARGET_COLUMNS = ["delay_occurred", "delay_days", "actual_completion_date"]
METADATA_COLUMNS = ["project_id", "project_name", "latitude", "longitude", "is_synthetic", "dataset_version"]

NUMERIC_FEATURES = [
    "land_area_ha",
    "affected_families",
    "approval_delay_days",
    "documentation_completion_pct",
    "compensation_progress_pct",
    "legal_dispute_count",
    "rehabilitation_progress_pct",
    "stakeholder_responsiveness_score",
    "historical_authority_performance_score",
    # Derived engineered features
    "approval_delay_ratio",
    "compensation_rehab_gap",
    "planned_duration_months",
    "land_per_family"
]

CATEGORICAL_FEATURES = [
    "project_type",
    "state",
    "current_stage",
    "notification_status",
    "approval_status",
    "compensation_status",
    "legal_dispute_status",
    "possession_status"
]


def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes domain-specific engineered features from raw predictors.
    """
    df_copy = df.copy()

    # 1. Approval delay ratio relative to land scale
    df_copy["approval_delay_ratio"] = df_copy["approval_delay_days"] / (df_copy["land_area_ha"] + 1.0)

    # 2. Compensation vs. Rehabilitation disparity
    df_copy["compensation_rehab_gap"] = np.abs(
        df_copy["compensation_progress_pct"] - df_copy["rehabilitation_progress_pct"]
    )

    # 3. Contractual planned duration in months
    start_dt = pd.to_datetime(df_copy["project_start_date"])
    plan_dt = pd.to_datetime(df_copy["planned_completion_date"])
    df_copy["planned_duration_months"] = (plan_dt - start_dt).dt.days / 30.4375

    # 4. Land density per affected family
    df_copy["land_per_family"] = df_copy["land_area_ha"] / (df_copy["affected_families"] + 1.0)

    return df_copy


def build_preprocessor() -> ColumnTransformer:
    """
    Constructs the ColumnTransformer pipeline for numeric scaling and one-hot encoding.
    """
    numeric_transformer = StandardScaler()
    categorical_transformer = OneHotEncoder(handle_unknown="ignore", sparse_output=False)

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ],
        remainder="drop"
    )
    return preprocessor


def fit_and_transform_pipeline(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    artifact_dir: str = "ml/artifacts/models"
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, List[str], ColumnTransformer]:
    """
    Fits preprocessor on train_df ONLY and transforms train, val, and test partitions.
    """
    # 1. Add engineered features
    train_eng = add_engineered_features(train_df)
    val_eng = add_engineered_features(val_df)
    test_eng = add_engineered_features(test_df)

    # 2. Build and fit preprocessor
    preprocessor = build_preprocessor()
    X_train = preprocessor.fit_transform(train_eng)
    X_val = preprocessor.transform(val_eng)
    X_test = preprocessor.transform(test_eng)

    # 3. Extract transformed feature names
    cat_encoder = preprocessor.named_transformers_["cat"]
    cat_feature_names = cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES).tolist()
    feature_names = NUMERIC_FEATURES + cat_feature_names

    # 4. Save preprocessor artifact
    out_dir = Path(artifact_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(preprocessor, out_dir / "preprocessor.joblib")
    joblib.dump(feature_names, out_dir / "feature_names.joblib")

    print(f"Preprocessed features count: {len(feature_names)}")
    print(f"X_train shape: {X_train.shape}, X_val shape: {X_val.shape}, X_test shape: {X_test.shape}")
    print(f"Saved preprocessor to {out_dir / 'preprocessor.joblib'}")

    return X_train, X_val, X_test, feature_names, preprocessor


if __name__ == "__main__":
    from ml.src.split_data import split_temporal
    train_df, val_df, test_df = split_temporal()
    fit_and_transform_pipeline(train_df, val_df, test_df)
