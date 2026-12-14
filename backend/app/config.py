import os
from pathlib import Path
from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "BhoomiDrishti"
    PROJECT_FULL_NAME: str = "AI-Based Predictive Land Acquisition Risk & Decision Support System"
    SIH_PROBLEM_ID: str = "SIH26017"
    VERSION: str = "0.1.0-prototype"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # Data Honesty & Disclaimer
    IS_DEMO_DATA: bool = True
    DATASET_DISCLAIMER: str = (
        "Prototype demonstration using synthetic data. "
        "Real-world model performance requires representative historical land-acquisition data."
    )

    # Server Bindings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    API_V1_PREFIX: str = "/api/v1"

    # Security
    SECRET_KEY: str = "bhoomidrishti-insecure-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours

    # Database
    DATABASE_URL: str = "sqlite:///./bhoomidrishti.db"

    # CORS
    BACKEND_CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:8000",
        "*"
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return []

    # Model Engine Configuration
    MODEL_ARTIFACTS_DIR: str = str((Path(__file__).resolve().parent.parent.parent / "ml" / "artifacts").resolve())
    DEFAULT_MODEL_VERSION: str = "v0.1.0-synthetic-demo"
    RISK_THRESHOLD_HIGH: float = 70.0
    RISK_THRESHOLD_MEDIUM: float = 40.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
