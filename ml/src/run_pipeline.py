#!/usr/bin/env python3
"""
BhoomiDrishti — Complete ML Pipeline Runner
Executes temporal split, preprocessing, model training, evaluation,
calibration, SHAP explainability, and artifact registration.
"""

import sys
from pathlib import Path

# Add repo root to python path
repo_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_root))

from ml.src.train_classifier import train_and_evaluate_classifiers
from ml.src.train_regressor import train_and_evaluate_regressors
from ml.src.stage_model import assess_stage_feasibility
from ml.src.explain import compute_global_shap_summary
from ml.src.save_metadata import generate_and_save_metadata


def main():
    print("*" * 70)
    print("BhoomiDrishti ML Pipeline Execution (Synthetic Demonstration Data)")
    print("*" * 70)

    # 1. Classification & Calibration
    print("\n>>> Step 1/5: Training Classifiers & Probability Calibration...")
    train_and_evaluate_classifiers()

    # 2. Regression
    print("\n>>> Step 2/5: Training Regressors for Delay Days...")
    train_and_evaluate_regressors()

    # 3. Stage Feasibility Analysis
    print("\n>>> Step 3/5: Assessing Stage-Level Prediction Feasibility...")
    assess_stage_feasibility()

    # 4. SHAP Explainability
    print("\n>>> Step 4/5: Computing Global SHAP Feature Importances...")
    compute_global_shap_summary()

    # 5. Metadata Registry
    print("\n>>> Step 5/5: Registering Model Version & Checksum Metadata...")
    generate_and_save_metadata()

    print("\n" + "*" * 70)
    print("ML Pipeline Execution Completed Successfully!")
    print("All artifacts stored in ml/artifacts/")
    print("*" * 70)


if __name__ == "__main__":
    main()
