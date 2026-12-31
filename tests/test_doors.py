import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("", {51076, 85912, 86128, 90138, 127033}),
        ("?is_external=true", {127033}),
        ("?is_external=false", {51076, 85912, 86128, 90138}),
    ],
)
def test_list_doors(
    client: TestClient, floor_url: str, query: str, expected: set[int]
) -> None:
    response = client.get(f"{floor_url}/doors{query}")

    assert response.status_code == 200
    assert {door["id"] for door in response.json()} == expected


@pytest.mark.parametrize(
    ("rooms", "expected"),
    [
        ("13/17", [51076]),
        ("17/13", [51076]),  # the order does not matter
        ("6/13", []),  # adjacent, but no door
    ],
)
def test_doors_between_rooms(
    client: TestClient, floor_url: str, rooms: str, expected: list[int]
) -> None:
    response = client.get(f"{floor_url}/{rooms}/doors")

    assert response.status_code == 200
    assert [door["id"] for door in response.json()] == expected


def test_add_door(client: TestClient, floor_url: str) -> None:
    pair = {"room_a": 6, "room_b": 13}

    response = client.post(f"{floor_url}/doors", json=pair)

    assert response.status_code == 201
    door = response.json()
    assert door["connects_rooms"] == [6, 13]
    assert door["is_external"] is False
    assert client.get(f"{floor_url}/6/13/doors").json() == [door]
    assert pair not in client.get(f"{floor_url}/adjacent-without-door").json()


@pytest.mark.parametrize(
    ("room_a", "room_b", "status"),
    [
        (7, 19, 409),  # not adjacent
        (6, 6, 409),  # same room
        (6, 999, 404),  # unknown second room
        (999, 6, 404),  # unknown first room
    ],
)
def test_invalid_room_pairs_are_rejected(
    client: TestClient, floor_url: str, room_a: int, room_b: int, status: int
) -> None:
    body = {"room_a": room_a, "room_b": room_b}

    assert client.post(f"{floor_url}/doors", json=body).status_code == status
    assert client.get(f"{floor_url}/{room_a}/{room_b}/doors").status_code == status
    assert len(client.get(f"{floor_url}/doors").json()) == 5


def test_add_door_on_unknown_floor(client: TestClient, building_url: str) -> None:
    response = client.post(
        f"{building_url}/floors/9/doors", json={"room_a": 6, "room_b": 13}
    )

    assert response.status_code == 404


def test_add_door_to_archived_building(
    client: TestClient, building_url: str, floor_url: str
) -> None:
    client.patch(f"{building_url}/archive")

    response = client.post(f"{floor_url}/doors", json={"room_a": 6, "room_b": 13})

    assert response.status_code == 409
