"""GET /tickets/{id} endpointaren probak."""

import pytest


def ticket_payload(**overrides):
    data = {
        "title": "Inprimagailuak ez du inprimatzen",
        "description": "Laneko inprimagailua ez da zerrendan agertzen.",
        "status": "open",
        "priority": "medium",
        "assignee": "ane",
    }
    data.update(overrides)
    return data


def test_get_ticket_returns_all_fields(client):
    created = client.post("/tickets", json=ticket_payload()).json()

    response = client.get(f"/tickets/{created['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert body["title"] == created["title"]
    assert body["description"] == created["description"]
    assert body["status"] == "open"
    assert body["priority"] == "medium"
    assert body["assignee"] == "ane"
    assert body["created_at"]
    assert body["updated_at"]


def test_get_ticket_uses_defaults_when_optional_fields_omitted(client):
    created = client.post("/tickets", json={"title": "Etiketa falta da"}).json()

    response = client.get(f"/tickets/{created['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "open"
    assert body["priority"] == "medium"
    assert body["description"] == ""
    assert body["assignee"] is None


def test_get_ticket_not_found(client):
    response = client.get("/tickets/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket ez da aurkitu"


@pytest.mark.parametrize("ticket_id", ["abc", "1.5"])
def test_get_ticket_invalid_id_returns_422(client, ticket_id):
    response = client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 422
