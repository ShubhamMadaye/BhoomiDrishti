# Synthetic Demonstration Dataset Directory

## Dataset Governance
All data generated within this folder is **Synthetic Demonstration Data**.

- Script: `generate_demo_dataset.py`
- Seed: Fixed integer seed (e.g. 2026) for deterministic reproducibility.
- Label: `delay_occurred` (Binary: 0 = On Time / Acceptable, 1 = Significant Delay).
- Secondary Target: `delay_days` (Continuous: estimated days of administrative delay).

## Integrity Rules
1. Predictors must **never** include `actual_completion_date`, `delay_days`, or `delay_occurred`.
2. All records contain an explicit column: `is_synthetic = True`.
3. Geographic coordinates are simulated points within bounding boxes for map rendering and are not actual land parcel coordinates.
