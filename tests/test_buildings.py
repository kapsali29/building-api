from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app import storage


def test_create_building_with_only_a_name(client: TestClient) -> None:
    response = client.post("/buildings", json={"name": "New Office"})

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "New Office"
    assert body["floors"] == []
    assert body["archived_at"] is None


def test_create_building_from_provided_file(
    client: TestClient, building_data: Any
) -> None:
    response = client.post("/buildings", json=building_data)

    assert response.status_code == 201
    floor = response.json()["floors"][0]
    assert len(floor["rooms"]) == 5
    assert len(floor["doors"]) == 5


@pytest.mark.parametrize("payload", [{}, {"name": ""}])
def test_create_building_requires_a_name(
    client: TestClient, payload: dict[str, str]
) -> None:
    assert client.post("/buildings", json=payload).status_code == 422


def test_created_building_is_saved_to_file(client: TestClient) -> None:
    building_id = client.post("/buildings", json={"name": "HQ"}).json()["id"]

    assert storage.load_buildings()[UUID(building_id)].name == "HQ"


def test_list_buildings_is_empty_at_start(client: TestClient) -> None:
    response = client.get("/buildings")

    assert response.status_code == 200
    assert response.json() == []


def test_list_buildings_hides_archived(client: TestClient) -> None:
    client.post("/buildings", json={"name": "Active"})
    archived_id = client.post("/buildings", json={"name": "Old"}).json()["id"]
    client.patch(f"/buildings/{archived_id}/archive")

    response = client.get("/buildings")

    assert [building["name"] for building in response.json()] == ["Active"]


def test_retrieve_building(
    client: TestClient, building_url: str, building_data: Any
) -> None:
    response = client.get(building_url)

    assert response.status_code == 200
    assert response.json()["name"] == building_data["name"]


def test_retrieve_building_with_malformed_id(client: TestClient) -> None:
    assert client.get("/buildings/not-a-uuid").status_code == 422


def test_update_building_name(client: TestClient, building_url: str) -> None:
    response = client.patch(building_url, json={"name": "New name"})

    assert response.status_code == 200
    body = client.get(building_url).json()
    assert body["name"] == "New name"
    assert len(body["floors"]) == 1


def test_update_building_rejects_empty_name(
    client: TestClient, building_url: str
) -> None:
    assert client.patch(building_url, json={"name": ""}).status_code == 422


def test_archive_building_keeps_it_in_the_file(
    client: TestClient, building_url: str
) -> None:
    response = client.patch(f"{building_url}/archive")

    assert response.status_code == 200
    assert response.json()["archived_at"] is not None
    assert client.get(building_url).status_code == 404

    building_id = UUID(response.json()["id"])
    assert storage.load_buildings()[building_id].archived_at is not None


def test_archived_building_cannot_be_changed(
    client: TestClient, building_url: str
) -> None:
    client.patch(f"{building_url}/archive")

    assert client.patch(f"{building_url}/archive").status_code == 409
    assert client.patch(building_url, json={"name": "New"}).status_code == 409


def test_unknown_building_returns_404(client: TestClient) -> None:
    url = f"/buildings/{uuid4()}"

    assert client.get(url).status_code == 404
    assert client.patch(url, json={"name": "New"}).status_code == 404
    assert client.patch(f"{url}/archive").status_code == 404
    assert client.get(f"{url}/floors").status_code == 404


def test_list_floors(client: TestClient, building_url: str) -> None:
    response = client.get(f"{building_url}/floors")

    assert response.status_code == 200
    assert [floor["level"] for floor in response.json()] == [0]
