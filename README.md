# BhoomiDrishti (भूमिदृष्टि)
## AI-Based Predictive Land Acquisition Risk & Decision Support System

> **SIH 2026 Problem Statement ID:** SIH26017  
> **Sub-theme:** AI, ML & Predictive Analytics for Infrastructure Governance and Public Administration  
> **System Classification:** Predictive Decision-Support & Field Intelligence Platform  
> **Operational Status:** Demonstration Prototype (Synthetic Demonstration Dataset)

---

### IMPORTANT NOTICE: DATASET DISCLAIMER & DATA HONESTY
> [!IMPORTANT]
> **DEMONSTRATION DATA NOTICE:** Smart India Hackathon (SIH) has not provided an operational real-world dataset for SIH26017. All data utilized within this development, testing, and demonstration environment is **synthetically generated demonstration data**.
>
> 1. This dataset is **NEVER** to be represented as official SIH data, Ministry data, or real land acquisition records.
> 2. No real government statistics, project names, affected-family figures, or court case records have been used or fabricated.
> 3. All geographic coordinates used in GIS visualizations are simulated coordinates designed solely for UI and spatial rendering verification.
> 4. All model evaluation metrics reported reflect performance on synthetic data distributions and **do NOT represent real-world predictive validity**. Real-world deployment requires representative historical land acquisition records.

---

### 1. Vision & Core Philosophy

Land acquisition is one of the most critical, high-risk bottlenecks in infrastructure development. Delays in land acquisition cascade into massive project budget overruns, delayed national infrastructure, and social friction.

Historically, administrative monitoring has been **reactive**: authorities discover a critical bottleneck only after months of stalled progress.

**BhoomiDrishti** transforms this workflow into a **proactive, closed-loop predictive decision-support system**:

$$\text{Data Ingestion} \rightarrow \text{Early Risk Detection} \rightarrow \text{SHAP Explanation} \rightarrow \text{Prioritization} \rightarrow \text{Actionable Recommendation} \rightarrow \text{Field Intervention} \rightarrow \text{Evidence Capture} \rightarrow \text{Risk Recalculation} \rightarrow \text{Immutable Audit Trail} \rightarrow \text{Continuous Learning}$$

---

### 2. High-Level Architecture

```
                                  BHOOMIDRISHTI
                                        |
                   +--------------------+--------------------+
                   |                                         |
                   ↓                                         ↓
          WEB COMMAND CENTER                            MOBILE APP
      (Executive & District GIS)                (Field Intelligence & Action)
      React / Vite / TypeScript                  Flutter / Dart / Offline Queue
                   |                                         |
                   +--------------------+--------------------+
                                        |
                                        ↓
                                 FASTAPI BACKEND
                          (REST API / JWT / RBAC / Audit)
                                        |
                 +----------------------+----------------------+
                 |                      |                      |
                 ↓                      ↓                      ↓
            PostgreSQL              ML ENGINE            ALERT ENGINE
        (Relational + Spatial)  (Scikit-Learn/SHAP)  (Severity Tiers)
                 |                      |                      |
                 +----------------------+----------------------+
                                        |
                                        ↓
                               DATA INGESTION LAYER
                                        |
                          +-------------+-------------+
                          |                           |
                          ↓                           ↓
                SYNTHETIC DEMO DATA            FUTURE REAL DATA
                 (Fixed Seed / v1)           (Standardized Adapters)
```

---

### 3. Repository Structure

```
bhoomidrishti/
├── AGENTS.md                  # 35 Permanent Engineering Rules & constraints
├── README.md                  # Project overview, architecture, & setup
├── .gitignore                 # Universal ignore rules
├── .env.example               # Centralized configuration blueprint
├── docker-compose.yml         # Containerized Postgres, Backend, Frontend
│
├── backend/                   # FastAPI Modular Monolith
│   ├── app/
│   │   ├── main.py            # ASGI application entrypoint & health endpoints
│   │   ├── config.py          # Centralized Pydantic BaseSettings
│   │   ├── database.py        # SQLAlchemy 2.0 Engine & Session management
│   │   ├── logging.py         # Structured logging configuration
│   │   ├── api/v1/router.py   # Modular v1 REST endpoints
│   │   ├── models/            # SQLAlchemy ORM entities
│   │   ├── schemas/           # Pydantic v2 schemas
│   │   ├── services/          # Core business & intervention logic
│   │   └── security/          # Password hashing, JWT & RBAC
│   ├── alembic/               # Database migration scripts
│   ├── Dockerfile             # Python 3.12 production container
│   └── requirements.txt       # Backend dependencies
│
├── frontend/                  # React 18 + Vite + TypeScript Web Command Center
│   ├── src/
│   │   ├── components/        # Reusable UI components & demo banners
│   │   ├── pages/             # Dashboard, Projects, Analytics, GIS, Alerts
│   │   ├── services/          # Axios HTTP client with auth interceptors
│   │   └── types/             # Shared TypeScript data contracts
│   ├── Dockerfile             # Multi-stage Nginx Vite container
│   └── package.json           # Frontend dependencies
│
├── mobile/                    # Flutter Field Intelligence & Intervention App
│   ├── lib/
│   │   ├── main.dart          # Entrypoint with demo indicator & health status
│   │   ├── core/              # Network client, offline queue, local storage
│   │   └── ...                # Feature-driven presentation & domain layers
│   └── pubspec.yaml           # Flutter dependencies
│
├── ml/                        # ML Pipeline & Reproducible Data Generator
│   ├── data/                  # Synthetic dataset generator & schema definitions
│   ├── src/                   # Preprocessing, training, calibration, SHAP
│   ├── artifacts/             # Serialized models, metric summaries, feature metadata
│   └── configs/               # Hyperparameter and split configurations
│
├── docs/                      # Architectural specifications & SIH compliance
└── scripts/                   # Environment bootstrap & validation scripts
```

---

### 4. Getting Started

#### Prerequisites
- Python 3.12+
- Node.js 20+ & npm
- Flutter SDK (for mobile development)
- Docker & Docker Compose (optional for containerized setup)

#### Environment Configuration
```bash
cp .env.example .env
```

#### Running the Backend
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Access the interactive OpenAPI documentation: `http://localhost:8000/docs`  
Health check endpoint: `http://localhost:8000/health`

#### Running the Web Command Center
```bash
cd frontend
npm install
npm run dev
```
Access the application: `http://localhost:5173`

---

### 5. Compliance & Engineering Governance

All engineering artifacts strictly adhere to the guidelines set in [AGENTS.md](file:///c:/Projects/bhmooidristi/AGENTS.md).
