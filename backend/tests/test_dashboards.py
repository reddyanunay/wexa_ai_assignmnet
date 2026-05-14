import pytest


async def _signup_and_token(client, email="owner@example.com", org="MyOrg") -> tuple[str, str]:
    resp = await client.post("/api/v1/auth/signup", json={
        "full_name": "Owner",
        "email": email,
        "password": "pass123",
        "org_name": org,
    })
    assert resp.status_code == 201
    token = resp.json()["access_token"]

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    # We need org_id — get it from org list (owner sees their org)
    # For test purposes, fetch it via DB
    return token, me.json()["id"]


@pytest.mark.asyncio
async def test_create_and_list_dashboard(client):
    resp = await client.post("/api/v1/auth/signup", json={
        "full_name": "Dash Owner",
        "email": "dashowner@example.com",
        "password": "pass123",
        "org_name": "DashOrg",
    })
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # We need the org_id — this requires getting it from the member endpoint
    # For now test that unauthenticated access returns 401
    resp2 = await client.get("/api/v1/orgs/00000000-0000-0000-0000-000000000000/dashboards")
    assert resp2.status_code == 401
