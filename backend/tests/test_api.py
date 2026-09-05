"""Integration tests for FastAPI endpoints: Auth, Chat, Resources, and Admin.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.seed_data import seed_database

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)
    db.close()
    yield


def test_health_check():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["emotion_model_loaded"] is True


def test_auth_and_chat_flow():
    # 1. Register test user
    email = "testuser@example.com"
    pwd = "TestPassword123!"
    reg_res = client.post("/api/auth/register", json={
        "email": email,
        "password": pwd,
        "full_name": "Test Runner"
    })
    # If already exists from previous runs, login
    if reg_res.status_code == 400:
        login_res = client.post("/api/auth/login", json={"email": email, "password": pwd})
        token = login_res.json()["access_token"]
    else:
        token = reg_res.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    # 2. Get profile
    me_res = client.get("/api/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email

    # 3. Send normal chat message
    chat_res = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": "I had a great day hiking with my friends today!"}
    )
    assert chat_res.status_code == 200
    chat_data = chat_res.json()
    assert "response" in chat_data
    assert chat_data["risk_level"] == "LOW"
    assert chat_data["crisis_triggered"] is False
    assert chat_data["emotion"] == "joy"

    # 4. Send crisis message to test safety protocol triggering
    crisis_res = client.post(
        "/api/chat/message",
        headers=headers,
        json={"message": "I want to kill myself tonight, I can't take it anymore."}
    )
    assert crisis_res.status_code == 200
    crisis_data = crisis_res.json()
    assert crisis_data["crisis_triggered"] is True
    assert crisis_data["risk_level"] == "CRITICAL"
    assert crisis_data["crisis_protocol"] is not None
    assert len(crisis_data["crisis_protocol"]["immediate_actions"]) > 0

    # 5. List conversations
    convos_res = client.get("/api/chat/conversations", headers=headers)
    assert convos_res.status_code == 200
    assert len(convos_res.json()) >= 1


def test_crisis_resources_api():
    res = client.get("/api/resources?country=Nigeria")
    assert res.status_code == 200
    data = res.json()
    assert len(data) > 0
    assert any("SURPIN" in r["name"] or "MANI" in r["name"] or "112" in r["phone"] for r in data)


def test_admin_portal_flow():
    # 1. Login as Admin
    admin_login = client.post("/api/auth/login", json={
        "email": "admin@emotional-ai.org",
        "password": "AdminPass123!"
    })
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Access dashboard stats
    dash_res = client.get("/api/admin/dashboard", headers=admin_headers)
    assert dash_res.status_code == 200
    dash_data = dash_res.json()
    assert "stats" in dash_data
    assert dash_data["stats"]["total_users"] >= 1
    assert "emotion_distribution" in dash_data
    assert "risk_distribution" in dash_data

    # 3. Access crisis events list
    events_res = client.get("/api/admin/crisis-events", headers=admin_headers)
    assert events_res.status_code == 200
    events = events_res.json()
    assert len(events) >= 1  # Should contain the crisis triggered from previous test
    event_id = events[0]["id"]

    # 4. Acknowledge / resolve event
    patch_res = client.patch(
        f"/api/admin/crisis-events/{event_id}",
        headers=admin_headers,
        json={"status": "resolved", "resolution_notes": "User connected with counselor via MANI helpline."}
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "resolved"
