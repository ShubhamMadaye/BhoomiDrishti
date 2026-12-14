from datetime import datetime, timezone
from sqlalchemy import Column, Integer, DateTime
from app.database import Base


class TimeStampedModel(Base):
    """
    Abstract base model providing standard timestamp tracking.
    """
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
