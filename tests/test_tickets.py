import pytest

@pytest.mark.asyncio
async def test_ticket_crud(client):
    # register & login
    await client.post("/auth/register", json={"email": "b@b.com", "password": "secret"})
    r = await client.post("/auth/login", data={"username": "b@b.com", "password": "secret"})
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # create
    r = await client.post("/tickets/", json={"title": "Bug", "description": "It broke"}, headers=headers)
    assert r.status_code == 201
    tid = r.json()["id"]

    # list
    r = await client.get("/tickets/", headers=headers)
    assert r.status_code == 200
    assert len(r.json()) == 1

    # get
    r = await client.get(f"/tickets/{tid}", headers=headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Bug"

    # update
    r = await client.patch(f"/tickets/{tid}", json={"status": "in_progress"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["status"] == "in_progress"

    # delete
    r = await client.delete(f"/tickets/{tid}", headers=headers)
    assert r.status_code == 204
