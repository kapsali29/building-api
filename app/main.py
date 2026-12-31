from datetime import UTC, datetime
from uuid import UUID

from fastapi import FastAPI, HTTPException

from app.models import (
    Building,
    BuildingCreate,
    BuildingUpdate,
    Door,
    Floor,
    Room,
    RoomPair,
)
from app.storage import load_buildings, save_buildings
from app.utils import get_active_building, get_floor, get_room

app = FastAPI(title="Building Management API")

buildings = load_buildings()


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    """Return current status of the service."""
    return {"status": "up"}


@app.post("/buildings", status_code=201, tags=["Buildings"])
async def create_building(data: BuildingCreate) -> Building:
    """Create Buildings"""
    building = Building(name=data.name, floors=data.floors)
    buildings[building.id] = building
    save_buildings(buildings)
    return building


@app.get("/buildings", tags=["Buildings"])
async def list_buildings() -> list[Building]:
    """List all stored Buildings"""
    return [building for building in buildings.values() if building.archived_at is None]


@app.get("/buildings/{building_id}", tags=["Buildings"])
async def retrieve_building(building_id: UUID) -> Building:
    """Retrieve a specific building stored in our in memory database"""
    building = buildings.get(building_id)
    if building is None or building.archived_at is not None:
        raise HTTPException(404, "Building not found")
    return building


@app.patch("/buildings/{building_id}/archive", tags=["Buildings"])
async def archive_building(building_id: UUID) -> Building:
    """Archive a building"""
    building = get_active_building(buildings, building_id)
    building.archived_at = datetime.now(UTC)
    building.is_archived = True
    save_buildings(buildings)
    return building


@app.patch("/buildings/{building_id}", tags=["Buildings"])
async def update_building(building_id: UUID, data: BuildingUpdate) -> Building:
    """Update building name"""
    building = get_active_building(buildings, building_id)
    building.name = data.name
    save_buildings(buildings)
    return building


@app.get("/buildings/{building_id}/floors", tags=["Floors"])
async def list_building_floors(building_id: UUID) -> list[Floor]:
    """List Building Floors"""
    building = get_active_building(buildings, building_id)
    return building.floors


@app.get("/buildings/{building_id}/floors/{level}/rooms", tags=["Rooms"])
async def list_floor_rooms(building_id: UUID, level: int) -> list[Room]:
    """List all rooms of a given floor"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    return list(floor.rooms.values())


@app.get("/buildings/{building_id}/floors/{level}/rooms/{room_id}", tags=["Rooms"])
async def retrieve_room(building_id: UUID, level: int, room_id: int) -> Room:
    """Retrieve room of a given floor"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    room = get_room(floor, room_id)
    return room


@app.get(
    "/buildings/{building_id}/floors/{level}/rooms/{room_id}/adjacent_rooms",
    tags=["Rooms"],
)
async def get_room_adjacent_rooms(
    building_id: UUID, level: int, room_id: int
) -> list[int]:
    """Retrieve all adjacent rooms for a given room ID"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    adjacent_rooms = get_room(floor, room_id).adjacent_rooms
    return adjacent_rooms


@app.get("/buildings/{building_id}/floors/{level}/doors", tags=["Doors"])
async def get_floor_doors(
    building_id: UUID, level: int, is_external: bool | None = None
) -> list[Door]:
    """List all doors of a given floor"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    return [
        door
        for door in floor.doors.values()
        if is_external is None or door.is_external == is_external
    ]


@app.get(
    "/buildings/{building_id}/floors/{level}/{room_a}/{room_b}/doors", tags=["Doors"]
)
async def get_connector_door(
    building_id: UUID, level: int, room_a: int, room_b: int
) -> list[Door]:
    """Get the door that connects two provided rooms"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    if not floor.has_rooms(room_a, room_b):
        raise HTTPException(404, "Room not found on this floor")
    if room_a not in floor.rooms[room_b].adjacent_rooms:
        raise HTTPException(409, "Rooms are not adjacent")
    return [
        door
        for door in floor.doors.values()
        if set(door.connects_rooms) == {room_a, room_b}
    ]


@app.get(
    "/buildings/{building_id}/floors/{level}/adjacent-without-door",
    tags=["Rooms"],
)
async def list_adjacent_without_door(building_id: UUID, level: int) -> list[RoomPair]:
    """List pairs of adjacent rooms that have no door between them."""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    return floor.adjacent_without_door()


@app.post(
    "/buildings/{building_id}/floors/{level}/doors", status_code=201, tags=["Doors"]
)
async def add_door(building_id: UUID, level: int, pair: RoomPair) -> Door:
    """Create a door to connect two adjacent rooms"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)

    if not floor.has_rooms(pair.room_a, pair.room_b):
        raise HTTPException(404, "Room not found on this floor")

    if pair.room_a not in floor.rooms[pair.room_b].adjacent_rooms:
        raise HTTPException(409, "Rooms are not adjacent")

    new_door = floor.add_door(pair.room_a, pair.room_b)
    save_buildings(buildings)
    return new_door
