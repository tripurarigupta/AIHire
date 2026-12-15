import os

# Fallback env vars for CI/GitHub Actions where .env does not exist.
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-pytest-only-123456")
os.environ.setdefault("LLM_ENABLED", "false")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app as fastapi_app
from app.models.base import Base
import app.models  # Registers all SQLAlchemy models on Base.metadata
from app.database.session import get_db

SQLALCHEMY_TEST_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as c:
        yield c
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def candidate_headers(client):
    client.post("/auth/register", json={
        "full_name": "Test Candidate",
        "email": "candidate@test.com",
        "password": "Password123!",
        "role": "candidate",
    })
    res = client.post("/auth/login", data={
        "username": "candidate@test.com",
        "password": "Password123!",
    })
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def recruiter_headers(client):
    client.post("/auth/register", json={
        "full_name": "Test Recruiter",
        "email": "recruiter@test.com",
        "password": "Password123!",
        "role": "recruiter",
    })
    res = client.post("/auth/login", data={
        "username": "recruiter@test.com",
        "password": "Password123!",
    })
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
