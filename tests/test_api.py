from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.db.database import engine
from app.db.dependencies import get_db


@pytest.fixture
def client():
    connection = engine.connect()
    transaction = connection.begin()

    def override_get_db():
        with Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
        ) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        transaction.rollback()
        connection.close()


def register_user(client):
    user = {
        "name": "Test User",
        "email": f"{uuid4().hex}@example.com",
        "password": "TestPassword123",
    }
    response = client.post("/api/v1/auth/register", json=user)
    assert response.status_code == 201
    return user


def login_user(client, user):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user["email"],
            "password": user["password"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_expense(client, headers):
    response = client.post(
        "/api/v1/expenses",
        headers=headers,
        json={
            "title": "Lunch",
            "amount": 150,
            "category": "Food",
            "spent_at": "2026-12-16T10:00:00Z",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_registration_and_login(client):
    user = register_user(client)
    headers = login_user(client, user)
    assert headers["Authorization"].startswith("Bearer ")


def test_duplicate_registration(client):
    user = register_user(client)
    response = client.post("/api/v1/auth/register", json=user)
    assert response.status_code == 409


def test_invalid_login(client):
    user = register_user(client)
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user["email"],
            "password": "WrongPassword123",
        },
    )
    assert response.status_code == 401


def test_unauthorized_access(client):
    response = client.get("/api/v1/expenses")
    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/api/v1/expenses",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


def test_expense_crud(client):
    headers = login_user(client, register_user(client))
    expense_id = create_expense(client, headers)
    url = f"/api/v1/expenses/{expense_id}"

    response = client.get("/api/v1/expenses", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get(url, headers=headers)
    assert response.status_code == 200

    response = client.patch(
        url, headers=headers, json={"amount": 200}
    )
    assert response.status_code == 200
    assert response.json()["amount"] == "200.00"

    response = client.delete(url, headers=headers)
    assert response.status_code == 204

    response = client.get(url, headers=headers)
    assert response.status_code == 404


def test_monthly_summary(client):
    headers = login_user(client, register_user(client))
    create_expense(client, headers)

    response = client.get(
        "/api/v1/expenses/summary/monthly",
        headers=headers,
        params={"year": 2026, "month": 12},
    )

    assert response.status_code == 200
    assert response.json()["total"] == "150.00"
    assert response.json()["expense_count"] == 1


def test_user_isolation(client):
    owner = login_user(client, register_user(client))
    other_user = login_user(client, register_user(client))

    expense_id = create_expense(client, owner)
    url = f"/api/v1/expenses/{expense_id}"

    response = client.get(url, headers=other_user)
    assert response.status_code == 404

    response = client.patch(
        url, headers=other_user, json={"amount": 500}
    )
    assert response.status_code == 404

    response = client.delete(url, headers=other_user)
    assert response.status_code == 404

    response = client.get(
        "/api/v1/expenses", headers=other_user
    )
    assert response.status_code == 200
    assert response.json() == []

    response = client.get(url, headers=owner)
    assert response.status_code == 200
    assert response.json()["amount"] == "150.00"

def test_invalid_expense_update(client):
    headers = login_user(client, register_user(client))
    expense_id = create_expense(client, headers)
    url = f"/api/v1/expenses/{expense_id}"

    for payload in [
        {"amount": None},
        {"amount": -100},
        {"title": None},
        {"category": None},
        {"spent_at": None},
    ]:
        response = client.patch(url, headers=headers, json=payload)
        assert response.status_code == 422

    response = client.patch(
        url, headers=headers, json={"description": None}
    )
    assert response.status_code == 200