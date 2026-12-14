#!/usr/bin/env python3
"""
BhoomiDrishti — Regression Pipeline for Continuous Delay Days
Predicts estimated delay horizon (delay_days) and computes MAE, RMSE, and R2.
"""

from pathlib import Path
import json
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import joblib

from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

from ml.src.split_data import split_temporal
from ml.src.preprocess import fit_and_transform_pipeline


def train_and_evaluate_regressors():
    print("=" * 65)
    print("BhoomiDrishti: ML Regression Training (Delay Horizon in Days)")
    print("=" * 65)

    # 1. Temporal Data Split
    train_df, val_df, test_df = split_temporal()

    y_train = train_df["delay_days"].values
    y_val = val_df["delay_days"].values
    y_test = test_df["delay_days"].values

    # 2. Preprocess (uses fitted transformers from pipeline)
    X_train, X_val, X_test, feature_names, _ = fit_and_transform_pipeline(
        train_df, val_df, test_df
    )

    # 3. Models
    models = {
        "Baseline_Ridge": Ridge(alpha=1.0, random_state=2026),
        "Candidate_RandomForestRegressor": RandomForestRegressor(
            n_estimators=150, max_depth=8, min_samples_split=6, random_state=2026
        ),
        "Candidate_GradientBoostingRegressor": GradientBoostingRegressor(
            n_estimators=120, learning_rate=0.08, max_depth=4, random_state=2026
        )
    }

    results = {}
    fitted_models = {}

    print("\n--- Regression Model Training & Validation ---")
    for name, model in models.items():
        model.fit(X_train, y_train)
        fitted_models[name] = model

        val_pred = model.predict(X_val)
        mae = mean_absolute_error(y_val, val_pred)
        rmse = root_mean_squared_error(y_val, val_pred)
        r2 = r2_score(y_val, val_pred)

        results[name] = {
            "mae": round(float(mae), 2),
            "rmse": round(float(rmse), 2),
            "r2": round(float(r2), 4)
        }
        print(f"[{name}] Val MAE: {mae:.2f} days | RMSE: {rmse:.2f} days | R2: {r2:.4f}")

    # 4. Model Selection by lowest validation RMSE
    best_name = min(results.keys(), key=lambda k: results[k]["rmse"])
    best_model = fitted_models[best_name]
    print(f"\nWinning Regressor: '{best_name}'")

    # 5. Held-Out Test Evaluation
    test_pred = best_model.predict(X_test)
    test_mae = mean_absolute_error(y_test, test_pred)
    test_rmse = root_mean_squared_error(y_test, test_pred)
    test_r2 = r2_score(y_test, test_pred)

    print("\n--- Final Test Set Evaluation (Unseen Partition) ---")
    print(f"Test MAE  : {test_mae:.2f} days")
    print(f"Test RMSE : {test_rmse:.2f} days")
    print(f"Test R²   : {test_r2:.4f}")

    # 6. Save Artifacts
    artifacts_dir = Path("ml/artifacts")
    (artifacts_dir / "models").mkdir(parents=True, exist_ok=True)
    (artifacts_dir / "metrics").mkdir(parents=True, exist_ok=True)

    joblib.dump(best_model, artifacts_dir / "models" / "regressor.joblib")

    metrics_report = {
        "disclaimer": (
            "Model performance shown in this prototype is measured on synthetic demonstration data "
            "and does not represent expected performance on real-world government or SIH operational data."
        ),
        "is_synthetic_evaluation": True,
        "evaluation_timestamp": datetime.now(timezone.utc).isoformat(),
        "selected_model": best_name,
        "models_compared": results,
        "test_partition_metrics": {
            "test_sample_count": len(y_test),
            "mae_days": round(float(test_mae), 2),
            "rmse_days": round(float(test_rmse), 2),
            "r2_score": round(float(test_r2), 4)
        }
    }

    metrics_file = artifacts_dir / "metrics" / "regression_metrics.json"
    with open(metrics_file, "w") as f:
        json.dump(metrics_report, f, indent=2)

    print(f"Saved regression metrics: {metrics_file}")
    print("=" * 65)

    return best_model, metrics_report


if __name__ == "__main__":
    train_and_evaluate_regressors()
