import sys
import os
from pathlib import Path

# Ensure backend root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.models import User, UserRole, Project, ModelVersion, ModelLifecycle
from app.security.auth import hash_password, create_access_token

# In-memory SQLite database for testing
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_admin_user(db_session):
    admin = User(
        email="admin_test@bhoomidrishti.gov.in",
        full_name="Admin Test User",
        hashed_password=hash_password("AdminSecurePass123!"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db_session.add(admin)
    db_session.flush()
    return admin


@pytest.fixture
def admin_token(test_admin_user):
    return create_access_token(subject=test_admin_user.id)


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def test_state_officer(db_session):
    officer = User(
        email="state_mh@bhoomidrishti.gov.in",
        full_name="Maharashtra State Officer",
        hashed_password=hash_password("OfficerPass123!"),
        role=UserRole.STATE_OFFICER,
        state_scope="Maharashtra",
        is_active=True,
    )
    db_session.add(officer)
    db_session.flush()
    return officer


@pytest.fixture
def state_officer_headers(test_state_officer):
    token = create_access_token(subject=test_state_officer.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_district_officer(db_session):
    officer = User(
        email="district_pune@bhoomidrishti.gov.in",
        full_name="Pune District Officer",
        hashed_password=hash_password("DistrictPass123!"),
        role=UserRole.DISTRICT_OFFICER,
        state_scope="Maharashtra",
        district_scope="Pune",
        is_active=True,
    )
    db_session.add(officer)
    db_session.flush()
    return officer


@pytest.fixture
def district_officer_headers(test_district_officer):
    token = create_access_token(subject=test_district_officer.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_viewer_user(db_session):
    viewer = User(
        email="viewer_pune@bhoomidrishti.gov.in",
        full_name="Pune Field Viewer",
        hashed_password=hash_password("ViewerPass123!"),
        role=UserRole.VIEWER,
        state_scope="Maharashtra",
        district_scope="Pune",
        is_active=True,
    )
    db_session.add(viewer)
    db_session.flush()
    return viewer


@pytest.fixture
def viewer_headers(test_viewer_user):
    token = create_access_token(subject=test_viewer_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_sample_project(db_session):
    proj = Project(
        project_id="TEST-PRJ-2026-001",
        project_name="Pune Ring Road Expressway Expansion",
        project_type="Expressway",
        state="Maharashtra",
        district="Pune",
        land_area_ha=145.5,
        affected_families=320,
        latitude=18.5204,
        longitude=73.8567,
        current_stage="Compensation",
        notification_status="Section 11 Published",
        documentation_completion_pct=72.0,
        approval_status="Approved",
        approval_delay_days=45,
        compensation_status="In Progress",
        compensation_progress_pct=35.0,
        legal_dispute_count=2,
        legal_dispute_status="Active Stay",
        possession_status="Not Commenced",
        rehabilitation_progress_pct=20.0,
        stakeholder_responsiveness_score=4.5,
        historical_authority_performance_score=6.2,
        project_start_date="2022-01-15",
        planned_completion_date="2024-12-31",
        is_synthetic=True,
    )
    db_session.add(proj)
    db_session.flush()
    return proj
