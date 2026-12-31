from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.models import Door, RoomPair
from app.storage import save_buildings
from app.utils import (
    buildings,
    get_active_building,
    get_floor,
)

router = APIRouter(prefix="/buildings/{building_id}/floors/{level}", tags=["Doors"])


@router.get("/doors", tags=["Doors"])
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


@router.get("/{room_a}/{room_b}/doors", tags=["Doors"])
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


@router.post("/doors", status_code=201, tags=["Doors"])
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
