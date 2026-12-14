#!/usr/bin/env python3
"""
BhoomiDrishti — Classification Pipeline & Model Comparison
Trains baseline (Logistic Regression) and candidates (Random Forest, Gradient Boosting),
performs probability calibration, and saves real computed metrics.
"""

from pathlib import Path
import json
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import joblib

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix
)

from ml.src.split_data import split_temporal
from ml.src.preprocess import fit_and_transform_pipeline


def train_and_evaluate_classifiers():
    print("=" * 65)
    print("BhoomiDrishti: ML Classification Training & Model Comparison")
    print("=" * 65)

    # 1. Temporal Data Split
    train_df, val_df, test_df = split_temporal()

    y_train = train_df["delay_occurred"].values
    y_val = val_df["delay_occurred"].values
    y_test = test_df["delay_occurred"].values

    # 2. Preprocess
    X_train, X_val, X_test, feature_names, preprocessor = fit_and_transform_pipeline(
        train_df, val_df, test_df
    )

    # 3. Define Baseline and Candidate Models
    models = {
        "Baseline_LogisticRegression": LogisticRegression(
            C=1.0, max_iter=1000, random_state=2026
        ),
        "Candidate_RandomForest": RandomForestClassifier(
            n_estimators=150, max_depth=8, min_samples_split=6, random_state=2026
        ),
        "Candidate_GradientBoosting": GradientBoostingClassifier(
            n_estimators=120, learning_rate=0.08, max_depth=4, random_state=2026
        )
    }

    results = {}
    fitted_models = {}

    print("\n--- Model Training & Validation Evaluation ---")
    for name, model in models.items():
        model.fit(X_train, y_train)
        fitted_models[name] = model

        # Predict on validation partition
        y_val_pred = model.predict(X_val)
        y_val_prob = model.predict_proba(X_val)[:, 1]

        acc = accuracy_score(y_val, y_val_pred)
        prec = precision_score(y_val, y_val_pred, zero_division=0)
        rec = recall_score(y_val, y_val_pred, zero_division=0)
        f1 = f1_score(y_val, y_val_pred, zero_division=0)
        roc_auc = roc_auc_score(y_val, y_val_prob)
        pr_auc = average_precision_score(y_val, y_val_prob)
        brier = brier_score_loss(y_val, y_val_prob)

        results[name] = {
            "validation_metrics": {
                "accuracy": round(float(acc), 4),
                "precision": round(float(prec), 4),
                "recall": round(float(rec), 4),
                "f1": round(float(f1), 4),
                "roc_auc": round(float(roc_auc), 4),
                "pr_auc": round(float(pr_auc), 4),
                "brier_score": round(float(brier), 4),
            }
        }
        print(f"[{name}] Val ROC-AUC: {roc_auc:.4f} | F1: {f1:.4f} | Acc: {acc:.4f} | Brier: {brier:.4f}")

    # 4. Model Selection based on validation ROC-AUC & F1
    best_candidate_name = max(
        results.keys(),
        key=lambda k: (results[k]["validation_metrics"]["roc_auc"] + results[k]["validation_metrics"]["f1"])
    )
    print(f"\nWinning Model Selected: '{best_candidate_name}'")
    best_uncalibrated = fitted_models[best_candidate_name]

    # 5. Probability Calibration (using Sigmoid / Platt scaling on Validation set)
    print("Fitting CalibratedClassifierCV on training partition...")
    calibrated_model = CalibratedClassifierCV(
        estimator=best_uncalibrated,
        method="sigmoid",
        cv=5
    )
    calibrated_model.fit(X_train, y_train)

    # 6. Final Evaluation on Held-Out Test Set
    y_test_pred = calibrated_model.predict(X_test)
    y_test_prob = calibrated_model.predict_proba(X_test)[:, 1]

    test_acc = accuracy_score(y_test, y_test_pred)
    test_prec = precision_score(y_test, y_test_pred, zero_division=0)
    test_rec = recall_score(y_test, y_test_pred, zero_division=0)
    test_f1 = f1_score(y_test, y_test_pred, zero_division=0)
    test_roc_auc = roc_auc_score(y_test, y_test_prob)
    test_pr_auc = average_precision_score(y_test, y_test_prob)
    test_brier = brier_score_loss(y_test, y_test_prob)
    test_cm = confusion_matrix(y_test, y_test_pred).tolist()

    print("\n--- Final Test Set Evaluation (Unseen Temporal Partition) ---")
    print(f"Test Accuracy      : {test_acc:.4f}")
    print(f"Test Precision     : {test_prec:.4f}")
    print(f"Test Recall        : {test_rec:.4f}")
    print(f"Test F1-Score      : {test_f1:.4f}")
    print(f"Test ROC-AUC       : {test_roc_auc:.4f}")
    print(f"Test PR-AUC        : {test_pr_auc:.4f}")
    print(f"Test Brier Score   : {test_brier:.4f}")
    print(f"Test Confusion Mtx : {test_cm} (TN, FP / FN, TP)")

    # 7. Save Artifacts
    artifacts_dir = Path("ml/artifacts")
    (artifacts_dir / "models").mkdir(parents=True, exist_ok=True)
    (artifacts_dir / "metrics").mkdir(parents=True, exist_ok=True)

    # Save calibrated production model and uncalibrated tree for SHAP
    joblib.dump(calibrated_model, artifacts_dir / "models" / "classifier_calibrated.joblib")
    joblib.dump(best_uncalibrated, artifacts_dir / "models" / "classifier_best_tree.joblib")
    joblib.dump(models["Baseline_LogisticRegression"], artifacts_dir / "models" / "classifier_baseline.joblib")

    final_metrics_report = {
        "disclaimer": (
            "Model performance shown in this prototype is measured on synthetic demonstration data "
            "and does not represent expected performance on real-world government or SIH operational data."
        ),
        "is_synthetic_evaluation": True,
        "evaluation_timestamp": datetime.now(timezone.utc).isoformat(),
        "selected_model": best_candidate_name,
        "calibration_method": "Platt Scaling (CalibratedClassifierCV, sigmoid)",
        "models_compared": results,
        "test_partition_metrics": {
            "test_sample_count": len(y_test),
            "accuracy": round(float(test_acc), 4),
            "precision": round(float(test_prec), 4),
            "recall": round(float(test_rec), 4),
            "f1": round(float(test_f1), 4),
            "roc_auc": round(float(test_roc_auc), 4),
            "pr_auc": round(float(test_pr_auc), 4),
            "brier_score": round(float(test_brier), 4),
            "confusion_matrix": test_cm,
        }
    }

    metrics_file = artifacts_dir / "metrics" / "classification_metrics.json"
    with open(metrics_file, "w") as f:
        json.dump(final_metrics_report, f, indent=2)

    print(f"\nSaved metrics report: {metrics_file}")
    print("=" * 65)

    return calibrated_model, final_metrics_report


if __name__ == "__main__":
    train_and_evaluate_classifiers()
