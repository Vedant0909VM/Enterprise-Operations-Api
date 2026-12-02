import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


def get_admin_headers():
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test Admin",
            "email": "testadmin@enterprise.com",
            "role": "admin",
            "password": "StrongPassword123",
        },
    )
    login_res = client.post(
        "/api/v1/auth/login",
        data={"username": "testadmin@enterprise.com", "password": "StrongPassword123"},
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "operational"


def test_unauthorized_access_blocked():
    response = client.get("/api/v1/departments/")
    assert response.status_code == 401


def test_full_enterprise_workflow():
    headers = get_admin_headers()

    # 1. Create Department
    dept_res = client.post(
        "/api/v1/departments/",
        json={"name": "Data Analytics", "location": "Nagpur", "budget": 250000},
        headers=headers,
    )
    assert dept_res.status_code == 201
    dept_id = dept_res.json()["id"]

    # 2. Create Project
    proj_res = client.post(
        "/api/v1/projects/",
        json={
            "title": "ETL Pipeline Automation",
            "description": "Automate daily warehouse ingestion",
            "status": "active",
            "department_id": dept_id,
        },
        headers=headers,
    )
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    # 3. Create Task
    task_res = client.post(
        "/api/v1/tasks/",
        json={
            "title": "Configure SQL Triggers",
            "priority": "high",
            "status": "completed",
            "project_id": proj_id,
            "assigned_to": 1,
        },
        headers=headers,
    )
    assert task_res.status_code == 201

    # 4. Verify Operations Overview Metrics
    overview_res = client.get("/api/v1/tasks/overview", headers=headers)
    assert overview_res.status_code == 200
    data = overview_res.json()
    assert data["total_departments"] == 1
    assert data["active_projects"] == 1
    assert data["completed_tasks"] == 1
    assert data["task_completion_rate_pct"] == 100.0