# AGENTS.md — Permanent Engineering Rules & Operational Guidelines
# BhoomiDrishti: AI-Based Predictive Land Acquisition Risk & Decision Support System
# SIH 2026 Problem Statement ID: SIH26017

## 1. Permanent Engineering Rules

1. **SIH26017 is the authoritative problem statement**: "Predictive Analytics System for Early Detection of Land Acquisition Delays" under sub-theme "AI, ML & Predictive Analytics for Infrastructure Governance and Public Administration."
2. **No real SIH operational dataset is currently available**: SIH has not provided an operational dataset for SIH26017. This is a non-negotiable project constraint.
3. **Current data is synthetic demonstration data**: The system uses a reproducible synthetic demonstration dataset for development, ML experimentation, testing, and demonstration.
4. **Never call synthetic data SIH data**: It must never be represented as SIH data, government data, real land records, or official state/district performance.
5. **Never fabricate real government statistics**: Do not cite synthetic figures as empirical government facts or official baseline statistics.
6. **Never fabricate real project records**: All demonstration projects are synthetic examples created for software validation.
7. **Never fabricate real coordinates**: All GIS coordinates are simulated geometric coordinates for demonstration and do not reflect actual survey boundaries or acquired parcels.
8. **Never fabricate ML metrics**: All model metrics (Accuracy, ROC-AUC, F1, PR-AUC, MAE, RMSE) must be computed directly by code from test data splits.
9. **Never claim synthetic model performance is real-world performance**: Synthetic benchmark metrics must always be accompanied by the explicit disclaimer: *"Model performance shown in this prototype is measured on synthetic demonstration data and does not represent expected performance on real-world government or SIH operational data."*
10. **Never assume production readiness from synthetic validation**: A model validated solely on synthetic distributions cannot be declared field-ready.
11. **Synthetic relationships are demonstration assumptions**: Relationships between approval delays, compensation pace, and final project delay are design assumptions simulating expected dynamics, not empirically proven causal truths.
12. **Never introduce target leakage**: Target variables and future outcome indicators must never enter feature preprocessing or training pipelines.
13. **Never use outcome variables as predictors**: Variables such as `actual_completion_date`, `delay_days`, and `delay_occurred` are strictly post-outcome targets.
14. **Never claim correlation is causation**: Use phrasing such as *"contributing to the model prediction"* rather than *"causing the delay"*.
15. **Never invent government procedures**: Recommendations are decision-support suggestions for authorized human officers, not statutory legal instructions.
16. **Never provide unsupported legal conclusions**: The platform flags administrative risks; it does not issue judicial rulings or statutory determinations.
17. **Every prediction must identify its model version**: Predictions are immutable records tied to a specific `model_version`, training artifact hash, and timestamp.
18. **Every important project update must be auditable**: Administrative changes, interventions, field updates, and risk recalculations must generate an immutable audit log.
19. **RBAC must be enforced server-side**: Frontend UI guards are cosmetic; FastAPI endpoints must strictly enforce role privileges (ADMIN, STATE_OFFICER, DISTRICT_OFFICER, VIEWER).
20. **District/state isolation must be enforced**: Officers assigned to District A or State X must never access, mutate, or view records in District B or State Y. Object-level authorization is mandatory.
21. **Mobile is for field intelligence/action**: Mobile handles offline updates, geo-tagged evidence capture, project reviews, and intervention execution.
22. **Web is for administration/analytics**: Web Command Center provides high-level executive KPIs, multi-district GIS overlays, trend analytics, model monitoring, and system administration.
23. **Recommendations must be traceable to risk drivers**: Recommendations originate strictly from model explainability factors and configurable business rules.
24. **Simulations must be labelled**: What-if scenario analyses must carry explicit banners: *"Simulation — not a guaranteed outcome."*
25. **GIS demo coordinates must be labelled synthetic**: Every map view must display a persistent visual indicator: *"DEMONSTRATION DATA — Synthetic Coordinates"*.
26. **Do not add technologies just for presentation**: Every architectural component (PostgreSQL, FastAPI, Vite, Flutter, Docker) must serve a concrete functional requirement.
27. **Do not create unnecessary microservices**: Use a clean, modular monolith to maintain transaction integrity, debugging simplicity, and predictable deployment.
28. **Do not use mock API responses once actual APIs exist**: All endpoints must execute real database queries, model inferences, and business logic.
29. **Do not silently swallow errors**: Structured exceptions with request IDs and clear diagnostic context must be returned and logged.
30. **Never hide uncertainty**: Clearly separate data completeness from model probability and prediction confidence.
31. **Production models require evaluation before promotion**: Candidate models must exceed baseline performance and pass drift/calibration checks before registry promotion.
32. **Real-world deployment requires representative operational data**: Real data integration must follow a formal migration, validation, and calibration protocol.
33. **Document unsupported requirements**: If a problem statement item lacks sufficient data (e.g. granular sub-stage telemetry), explicitly note *"Stage-wise prediction requires stage-specific historical data."*
34. **Prefer maintainable code over complexity**: Write idiomatic, type-safe, tested, and self-documenting code.
35. **Test critical workflows**: End-to-end loops (prediction $\rightarrow$ intervention $\rightarrow$ field update $\rightarrow$ recalculation $\rightarrow$ audit) must have automated test coverage.
