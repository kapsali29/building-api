import pytest
from fastapi.testclient import TestClient


def test_list_rooms(client: TestClient, floor_url: str) -> None:
    response = client.get(f"{floor_url}/rooms")

    assert response.status_code == 200
    assert {room["id"] for room in response.json()} == {6, 7, 13, 17, 19}


def test_retrieve_room(client: TestClient, floor_url: str) -> None:
    response = client.get(f"{floor_url}/rooms/6")

    assert response.status_code == 200
    assert response.json() == {
        "id": 6,
        "name": "11594",
        "category": "LIVING_ROOM",
        "adjacent_rooms": [13, 17, 19],
    }


def test_list_adjacent_rooms(client: TestClient, floor_url: str) -> None:
    response = client.get(f"{floor_url}/rooms/7/adjacent_rooms")

    assert response.status_code == 200
    assert response.json() == [13, 17]


def test_adjacent_rooms_without_door(client: TestClient, floor_url: str) -> None:
    response = client.get(f"{floor_url}/adjacent-without-door")

    assert response.status_code == 200
    pairs = {(pair["room_a"], pair["room_b"]) for pair in response.json()}
    assert pairs == {(6, 13), (6, 19), (7, 13)}


@pytest.mark.parametrize("path", ["rooms/999", "rooms/999/adjacent_rooms"])
def test_unknown_room_returns_404(
    client: TestClient, floor_url: str, path: str
) -> None:
    assert client.get(f"{floor_url}/{path}").status_code == 404


def test_unknown_floor_returns_404(client: TestClient, building_url: str) -> None:
    assert client.get(f"{building_url}/floors/9/rooms").status_code == 404
