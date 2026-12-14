# ML Subsystem — BhoomiDrishti (SIH26017)

## Important Data Availability Fact & Disclaimer
> [!IMPORTANT]
> Smart India Hackathon (SIH) has **NOT** provided an operational real-world dataset for SIH26017.
> Therefore, this ML subsystem is constructed around a **reproducible synthetic demonstration dataset** (`ml/data/generate_demo_dataset.py`).
>
> All training, validation, and calibration pipelines reflect simulated demonstration data.
> **Never claim that model performance on synthetic demonstration data represents real-world government performance.**

## Directory Structure
- `data/`: Reproducible data generation scripts and raw/processed data storage.
- `src/`: Core Python modules for data validation, leakage detection, feature engineering, baseline training, calibration, SHAP explainability, and drift detection.
- `artifacts/`: Serialized model artifacts, evaluation metrics, explainability plots, and model version metadata.
- `configs/`: Experimentation parameters and feature schemas.
