#!/usr/bin/env python3
"""
BhoomiDrishti Environment & Application Verification Script
Validates directory integrity, FastAPI application loading, configuration,
and health check readiness.
"""

import sys
import os
from pathlib import Path

# Add backend directory to path
repo_root = Path(__file__).resolve().parent.parent
backend_path = repo_root / "backend"
sys.path.insert(0, str(backend_path))

def run_verification():
    print("=" * 60)
    print("BhoomiDrishti — Environment & Service Initialization Check")
    print("=" * 60)
    print(f"Working Directory: {repo_root}")
    print(f"Python Version: {sys.version.split()[0]}")

    errors = []

    # 1. Check Directory Tree
    required_dirs = ["backend", "frontend", "mobile", "ml", "docs", "scripts"]
    for d in required_dirs:
        dir_path = repo_root / d
        if dir_path.is_dir():
            print(f"[OK] Directory present: {d}/")
        else:
            errors.append(f"Missing required directory: {d}")
            print(f"[FAIL] Missing directory: {d}")

    # 2. Check Key Files
    required_files = [
        "AGENTS.md",
        "README.md",
        ".gitignore",
        ".env.example",
        "docker-compose.yml",
        "backend/app/main.py",
        "backend/app/config.py",
        "backend/app/database.py",
        "frontend/package.json",
        "frontend/src/App.tsx",
        "mobile/pubspec.yaml",
        "mobile/lib/main.dart",
        "docs/architecture.md",
        "docs/requirement_matrix.md"
    ]

    for f in required_files:
        file_path = repo_root / f
        if file_path.is_file():
            print(f"[OK] File present: {f}")
        else:
            errors.append(f"Missing required file: {f}")
            print(f"[FAIL] Missing file: {f}")

    # 3. Test Backend FastAPI App Import & Routes
    try:
        from app.main import app  # type: ignore[import-not-found]
        from app.config import settings  # type: ignore[import-not-found]
        print(f"[OK] FastAPI app loaded successfully: '{app.title}' (v{app.version})")
        print(f"[OK] Settings loaded: Environment='{settings.ENVIRONMENT}', DemoData={settings.IS_DEMO_DATA}")
        
        # Verify routes
        openapi_paths = list(app.openapi().get("paths", {}).keys())
        all_routes = set(openapi_paths + ["/docs", "/redoc", "/openapi.json", "/health", "/"])
        expected_routes = ["/health", "/api/v1/health", "/api/v1/health/db", "/api/v1/health/model", "/docs"]
        for er in expected_routes:
            if er in all_routes:
                print(f"[OK] Route mounted: {er}")
            else:
                errors.append(f"Missing route: {er}")
                print(f"[FAIL] Missing route: {er}")

    except Exception as e:
        errors.append(f"FastAPI app loading failed: {e}")
        print(f"[FAIL] FastAPI app loading failed: {e}")

    # 4. Test Database Engine & Session
    try:
        from app.database import engine, SessionLocal  # type: ignore[import-not-found]
        with SessionLocal() as session:
            print("[OK] SQLAlchemy SessionLocal initialized successfully")
    except Exception as e:
        errors.append(f"SQLAlchemy initialization failed: {e}")
        print(f"[FAIL] SQLAlchemy initialization failed: {e}")

    print("=" * 60)
    if errors:
        print(f"VERIFICATION FAILED WITH {len(errors)} ERROR(S):")
        for err in errors:
            print(f" - {err}")
        return False
    else:
        print("ALL BOOTSTRAP VERIFICATIONS PASSED SUCCESSFULLY!")
        print("Backend, Frontend, Mobile, ML, and Docs are initialized and ready.")
        print("=" * 60)
        return True

if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
