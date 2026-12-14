from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class SystemHealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str
    is_demo_data: bool
    disclaimer: str
    timestamp: datetime


class DatabaseHealthResponse(BaseModel):
    status: str
    database: str
    connected: bool
    details: Optional[str] = None
    timestamp: datetime


class ModelHealthResponse(BaseModel):
    status: str
    model_version: str
    loaded: bool
    is_synthetic_evaluation: bool
    disclaimer: str
    timestamp: datetime
