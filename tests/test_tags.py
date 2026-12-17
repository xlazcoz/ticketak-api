"""Etiketen (tags) probak: normalizazioa, mugak eta iragazketa."""

import pytest


def payload(**overrides):
    data = {
        "title": "Etiketen proba",
        "description": "Etiketen portaera egiaztatzeko ticket sintetikoa.",
        "status": "open",
        "priority": "medium",
        "assignee": "ane",
    }
    data.update(overrides)
    return data


def test_create_normalizes_tags_to_lowercase_and_strips_spaces(client):
    response = client.post("/tickets", json=payload(tags=[" Bug ", "UI"]))

    assert response.status_code == 201
    assert response.json()["tags"] == ["bug", "ui"]


def test_create_without_tags_returns_empty_list(client):
    response = client.post("/tickets", json=payload())

    assert response.status_code == 201
    assert response.json()["tags"] == []


def test_create_deduplicates_tags_preserving_order(client):
    response = client.post("/tickets", json=payload(tags=[" Bug ", "ui", "BUG", "API", "api"]))

    assert response.status_code == 201
    assert response.json()["tags"] == ["bug", "ui", "api"]


def test_create_deduplicates_before_applying_max_limit(client):
    response = client.post("/tickets", json=payload(tags=["bug"] * 6))

    assert response.status_code == 201
    assert response.json()["tags"] == ["bug"]


@pytest.mark.parametrize(
    "tags",
    [
        ["t1", "t2", "t3", "t4", "t5", "t6"],  # gehienez 5 (desberdinak)
        ["x" * 31],  # 30 karaktere baino gehiago
        [""],  # hutsik
        ["   "],  # zuriuneak kendu ondoren hutsik
    ],
)
def test_create_rejects_invalid_tags(client, tags):
    response = client.post("/tickets", json=payload(tags=tags))

    assert response.status_code == 422


def test_patch_without_tags_keeps_existing_tags(client):
    created = client.post("/tickets", json=payload(tags=["bug", "ui"])).json()

    response = client.patch(f"/tickets/{created['id']}", json={"priority": "high"})

    assert response.status_code == 200
    assert response.json()["tags"] == ["bug", "ui"]
    assert response.json()["priority"] == "high"


def test_patch_replaces_whole_tag_list(client):
    created = client.post("/tickets", json=payload(tags=["bug", "ui"])).json()

    response = client.patch(f"/tickets/{created['id']}", json={"tags": ["API"]})

    assert response.status_code == 200
    assert response.json()["tags"] == ["api"]


def test_patch_can_clear_tags(client):
    created = client.post("/tickets", json=payload(tags=["bug"])).json()

    response = client.patch(f"/tickets/{created['id']}", json={"tags": []})

    assert response.status_code == 200
    assert response.json()["tags"] == []


def test_patch_deduplicates_tags(client):
    created = client.post("/tickets", json=payload(tags=["bug"])).json()

    response = client.patch(
        f"/tickets/{created['id']}", json={"tags": [" Bug ", "api", "BUG"]}
    )

    assert response.status_code == 200
    assert response.json()["tags"] == ["bug", "api"]


def test_patch_rejects_invalid_tags(client):
    created = client.post("/tickets", json=payload(tags=["bug"])).json()

    response = client.patch(f"/tickets/{created['id']}", json={"tags": ["x" * 31]})

    assert response.status_code == 422


def test_patch_rejects_null_tags(client):
    created = client.post("/tickets", json=payload(tags=["bug"])).json()

    response = client.patch(f"/tickets/{created['id']}", json={"tags": None})

    assert response.status_code == 422


def test_list_filters_by_tag_normalized(client):
    client.post("/tickets", json=payload(title="Bug bat", tags=["bug"]))
    client.post("/tickets", json=payload(title="UI gaia", tags=["ui"]))

    response = client.get("/tickets?tag=BUG")

    assert response.status_code == 200
    assert [ticket["title"] for ticket in response.json()] == ["Bug bat"]


def test_list_returns_empty_for_unknown_tag(client):
    client.post("/tickets", json=payload(tags=["bug"]))

    response = client.get("/tickets?tag=noexiste")

    assert response.status_code == 200
    assert response.json() == []


def test_list_combines_tag_with_status_and_priority(client):
    client.post(
        "/tickets",
        json=payload(title="Bug irekia", status="open", priority="high", tags=["bug"]),
    )
    client.post(
        "/tickets",
        json=payload(title="Bug itxia", status="closed", priority="high", tags=["bug"]),
    )
    client.post(
        "/tickets",
        json=payload(title="Bug baxua", status="open", priority="low", tags=["bug"]),
    )
    client.post(
        "/tickets",
        json=payload(title="UI irekia", status="open", priority="high", tags=["ui"]),
    )

    response = client.get("/tickets?tag=bug&status=open&priority=high")

    assert response.status_code == 200
    assert [ticket["title"] for ticket in response.json()] == ["Bug irekia"]
