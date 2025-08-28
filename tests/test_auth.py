import pytest

@pytest.mark.asyncio
async def test_register_and_login(client):
    # register
    r = await client.post("/auth/register", json={"email": "a@a.com", "password": "secret"})
    assert r.status_code == 201
    # login
    r = await client.post("/auth/login", data={"username": "a@a.com", "password": "secret"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    assert token
