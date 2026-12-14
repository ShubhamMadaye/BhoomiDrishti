#!/usr/bin/env python3
"""
BhoomiDrishti — MLOps Model Version & Metadata Registry Logger
Records immutable model artifact hashes, training parameters, and metrics.
"""

from pathlib import Path
import json
import hashlib
from datetime import datetime, timezone
import joblib


def generate_and_save_metadata(model_version: str = "v0.1.0-synthetic-demo"):
    artifacts_dir = Path("ml/artifacts")
    model_file = artifacts_dir / "models" / "classifier_calibrated.joblib"
    cls_metrics_file = artifacts_dir / "metrics" / "classification_metrics.json"
    reg_metrics_file = artifacts_dir / "metrics" / "regression_metrics.json"
    features_file = artifacts_dir / "models" / "feature_names.joblib"

    if not model_file.exists():
        raise FileNotFoundError(f"Model file not found: {model_file}")

    # Compute SHA-256 hash of trained model artifact
    with open(model_file, "rb") as f:
        model_hash = hashlib.sha256(f.read()).hexdigest()

    feature_names = joblib.load(features_file) if features_file.exists() else []
    
    cls_metrics = {}
    if cls_metrics_file.exists():
        with open(cls_metrics_file, "r") as f:
            cls_metrics = json.load(f)

    reg_metrics = {}
    if reg_metrics_file.exists():
        with open(reg_metrics_file, "r") as f:
            reg_metrics = json.load(f)

    metadata = {
        "model_version": model_version,
        "dataset_version": "v1.0-synthetic-demo",
        "model_artifact_sha256": model_hash,
        "training_timestamp": datetime.now(timezone.utc).isoformat(),
        "lifecycle_status": "VALIDATED",
        "primary_task": "Binary Classification (delay_occurred)",
        "secondary_task": "Continuous Regression (delay_days)",
        "features_count": len(feature_names),
        "selected_classifier": cls_metrics.get("selected_model", "Unknown"),
        "calibration_applied": cls_metrics.get("calibration_method", "None"),
        "test_classification_metrics": cls_metrics.get("test_partition_metrics", {}),
        "test_regression_metrics": reg_metrics.get("test_partition_metrics", {}),
        "data_honesty_disclaimer": (
            "Model performance shown in this prototype is measured on synthetic demonstration data "
            "and does not represent expected performance on real-world government or SIH operational data."
        )
    }

    meta_dir = artifacts_dir / "metadata"
    meta_dir.mkdir(parents=True, exist_ok=True)
    out_path = meta_dir / "model_version.json"
    with open(out_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print("=" * 65)
    print(f"MLOps Metadata Registered: {model_version}")
    print(f"SHA256 Hash: {model_hash[:16]}...")
    print(f"Saved to: {out_path}")
    print("=" * 65)

    return metadata


if __name__ == "__main__":
    generate_and_save_metadata()
