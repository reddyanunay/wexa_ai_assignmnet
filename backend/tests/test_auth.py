import pytest


@pytest.mark.asyncio
async def test_signup_and_login(client):
    # Signup
    resp = await client.post("/api/v1/auth/signup", json={
        "full_name": "Test User",
        "email": "test@example.com",
        "password": "StrongPass123!",
        "org_name": "Test Org",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data

    # Duplicate email should 409
    resp2 = await client.post("/api/v1/auth/signup", json={
        "full_name": "Another",
        "email": "test@example.com",
        "password": "pass",
        "org_name": "Other",
    })
    assert resp2.status_code == 409

    # Login
    resp3 = await client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "StrongPass123!",
    })
    assert resp3.status_code == 200
    assert "access_token" in resp3.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/signup", json={
        "full_name": "U",
        "email": "u2@example.com",
        "password": "correct",
        "org_name": "Org2",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "u2@example.com",
        "password": "wrong",
    })
    assert resp.status_code == 401
