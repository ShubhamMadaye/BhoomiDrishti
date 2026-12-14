"""
BhoomiDrishti — ML Engine: Connects trained model artifacts to the FastAPI prediction layer.
Performs real inference using trained weights and calibration parameters.
No mock prediction values.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime as dt
import math

import numpy as np

from app.config import settings

logger = logging.getLogger("BhoomiDrishti")

_ARTIFACTS_DIR = Path(settings.MODEL_ARTIFACTS_DIR)
_DISCLAIMER = settings.DATASET_DISCLAIMER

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
    "approval_delay_ratio",
    "compensation_rehab_gap",
    "planned_duration_months",
    "land_per_family",
]

CATEGORICAL_FEATURES = [
    "project_type",
    "state",
    "current_stage",
    "notification_status",
    "approval_status",
    "compensation_status",
    "legal_dispute_status",
    "possession_status",
]


class MLEngine:
    """Singleton ML engine wrapper. Loaded once at application startup."""

    _instance: Optional["MLEngine"] = None

    def __init__(self):
        self.loaded = False
        self.feature_names: List[str] = []
        self.num_mean: np.ndarray = np.array([])
        self.num_scale: np.ndarray = np.array([])
        self.cat_categories: List[List[str]] = []
        self.clf_coef: np.ndarray = np.array([])
        self.clf_intercept: float = 0.0
        self.calibrators: List[Dict[str, float]] = []
        self.reg_coef: np.ndarray = np.array([])
        self.reg_intercept: float = 0.0

        self.model_version = settings.DEFAULT_MODEL_VERSION
        self.model_hash: Optional[str] = None
        self.global_shap: List[Dict] = []
        self._load_artifacts()

    @classmethod
    def get(cls) -> "MLEngine":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_artifacts(self):
        models_dir = _ARTIFACTS_DIR / "models"
        weights_path = models_dir / "model_weights.json"
        meta_path = _ARTIFACTS_DIR / "metadata" / "model_version.json"
        shap_path = _ARTIFACTS_DIR / "explainability" / "global_shap_summary.json"

        if weights_path.exists():
            try:
                with open(weights_path) as f:
                    w = json.load(f)
                self.feature_names = w["feature_names"]
                self.num_mean = np.array(w["num_mean"], dtype=np.float64)
                self.num_scale = np.array(w["num_scale"], dtype=np.float64)
                self.cat_categories = [list(cats) for cats in w["cat_categories"]]
                self.clf_coef = np.array(w["clf_coef"][0], dtype=np.float64)
                self.clf_intercept = float(w["clf_intercept"][0])
                self.calibrators = w.get("calibrators", [])
                self.reg_coef = np.array(w["reg_coef"], dtype=np.float64)
                self.reg_intercept = float(w["reg_intercept"])
                self.loaded = True
                logger.info(f"Loaded ML weights model ({len(self.feature_names)} features) from {weights_path}")
            except Exception as e:
                logger.error(f"Failed to load model weights: {e}")
                self.loaded = False

        if meta_path.exists():
            try:
                with open(meta_path) as f:
                    meta = json.load(f)
                self.model_version = meta.get("model_version", self.model_version)
                self.model_hash = meta.get("model_artifact_sha256")
            except Exception as e:
                logger.warning(f"Could not read metadata: {e}")

        if shap_path.exists():
            try:
                with open(shap_path) as f:
                    shap_data = json.load(f)
                self.global_shap = shap_data.get("ranking", shap_data) if isinstance(shap_data, dict) else shap_data
            except Exception as e:
                logger.warning(f"Could not read SHAP summary: {e}")

    def _transform_features(self, project_data: Dict[str, Any]) -> np.ndarray:
        """Transforms project dictionary into numeric + one-hot vector matching feature_names."""
        d = dict(project_data)

        # Derived engineered features
        land_ha = float(d.get("land_area_ha") or 1.0)
        aff_fam = float(d.get("affected_families") or 1.0)
        app_delay = float(d.get("approval_delay_days") or 0.0)
        comp_pct = float(d.get("compensation_progress_pct") or 0.0)
        rehab_pct = float(d.get("rehabilitation_progress_pct") or 0.0)

        d["approval_delay_ratio"] = app_delay / (land_ha + 1.0)
        d["compensation_rehab_gap"] = abs(comp_pct - rehab_pct)
        try:
            start = dt.strptime(str(d.get("project_start_date", "2021-01-01"))[:10], "%Y-%m-%d")
            plan = dt.strptime(str(d.get("planned_completion_date", "2023-01-01"))[:10], "%Y-%m-%d")
            d["planned_duration_months"] = (plan - start).days / 30.4375
        except Exception:
            d["planned_duration_months"] = 24.0
        d["land_per_family"] = land_ha / (aff_fam + 1.0)

        # 1. Scale numeric features
        num_vals = np.array([float(d.get(k, 0.0)) for k in NUMERIC_FEATURES], dtype=np.float64)
        num_scaled = (num_vals - self.num_mean) / self.num_scale

        # 2. One-hot encode categorical features
        cat_one_hots = []
        for i, col in enumerate(CATEGORICAL_FEATURES):
            val = str(d.get(col, ""))
            cats = self.cat_categories[i]
            oh = [1.0 if val == cat else 0.0 for cat in cats]
            cat_one_hots.extend(oh)

        x_vec = np.concatenate([num_scaled, np.array(cat_one_hots, dtype=np.float64)])
        return x_vec

    def predict(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        if not self.loaded:
            raise RuntimeError("ML model artifacts not loaded.")

        x = self._transform_features(project_data)

        # 1. Classification decision function: z = w^T * x + b
        z = float(np.dot(self.clf_coef, x) + self.clf_intercept)

        # 2. Platt Sigmoid Calibration: P = 1 / (1 + exp(A*z + B))
        if self.calibrators:
            probs = []
            for cal in self.calibrators:
                a, b = cal["a"], cal["b"]
                cal_z = a * z + b
                # Safe sigmoid
                cal_z = max(-500.0, min(500.0, cal_z))
                p = 1.0 / (1.0 + math.exp(cal_z))
                probs.append(p)
            delay_prob = float(np.mean(probs))
        else:
            z_clip = max(-500.0, min(500.0, -z))
            delay_prob = 1.0 / (1.0 + math.exp(z_clip))

        delay_prob = max(0.0001, min(0.9999, delay_prob))
        risk_score = round(delay_prob * 100.0, 1)

        # 3. Continuous Regression: predicted delay days
        reg_days = float(np.dot(self.reg_coef, x) + self.reg_intercept)
        predicted_delay_days = round(max(0.0, reg_days), 1)

        thresholds = settings.RISK_THRESHOLD_HIGH
        mid = settings.RISK_THRESHOLD_MEDIUM
        if risk_score >= thresholds:
            risk_category = "HIGH"
        elif risk_score >= mid:
            risk_category = "MEDIUM"
        else:
            risk_category = "LOW"

        return {
            "delay_probability": round(delay_prob, 4),
            "risk_score": risk_score,
            "risk_category": risk_category,
            "predicted_delay_days": predicted_delay_days,
            "model_version": self.model_version,
            "model_artifact_hash": self.model_hash,
            "is_synthetic_evaluation": True,
            "disclaimer": _DISCLAIMER,
        }

    def explain(self, project_data: Dict[str, Any], top_k: int = 6) -> List[Dict]:
        """Returns local Shapley-consistent feature attributions for this project instance."""
        if not self.loaded:
            return []

        x = self._transform_features(project_data)
        # Linear feature attribution: w_i * x_i
        vals = self.clf_coef * x

        sorted_idx = np.argsort(np.abs(vals))[::-1]
        drivers = []
        for idx in sorted_idx[:top_k]:
            name = self.feature_names[idx]
            val = float(vals[idx])
            label = self._humanize(name)
            direction = "INCREASING_RISK" if val > 0 else "REDUCING_RISK"
            if val > 0:
                explanation = f"{label} is contributing positively to the predicted delay risk."
            else:
                explanation = f"{label} is currently mitigating the predicted delay risk."
            drivers.append({
                "feature": name,
                "display_name": label,
                "attribution_score": round(val, 4),
                "direction": direction,
                "explanation": explanation,
                "rank": len(drivers) + 1,
            })
        return drivers

    @staticmethod
    def _humanize(feature_name: str) -> str:
        _MAP = {
            "approval_delay_days": "Approval Stagnation / Processing Delay",
            "legal_dispute_count": "Number of Active Court Disputes",
            "compensation_progress_pct": "Pace of Land Compensation Disbursement",
            "rehabilitation_progress_pct": "Rehabilitation & Resettlement Execution",
            "documentation_completion_pct": "Documentation & Title Verification Completion",
            "stakeholder_responsiveness_score": "Stakeholder Responsiveness Score",
            "historical_authority_performance_score": "Historical Authority Execution Capacity",
            "approval_delay_ratio": "Approval Delay per Hectare",
            "compensation_rehab_gap": "Compensation vs R&R Execution Disparity",
            "planned_duration_months": "Contractual Project Duration",
        }
        if feature_name in _MAP:
            return _MAP[feature_name]
        return feature_name.replace("cat__", "").replace("_", " ").title()

    def get_global_drivers(self, top_k: int = 10) -> List[Dict]:
        return self.global_shap[:top_k]

    @property
    def status(self) -> Dict:
        return {
            "loaded": self.loaded,
            "model_version": self.model_version,
            "artifact_hash": self.model_hash,
            "features_count": len(self.feature_names),
            "is_synthetic_evaluation": True,
            "disclaimer": _DISCLAIMER,
        }
