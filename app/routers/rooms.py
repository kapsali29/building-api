from uuid import UUID

from fastapi import APIRouter

from app.models import Room, RoomPair
from app.utils import buildings, get_active_building, get_floor, get_room

router = APIRouter(prefix="/buildings/{building_id}/floors/{level}", tags=["Rooms"])


@router.get("/rooms", tags=["Rooms"])
async def list_floor_rooms(building_id: UUID, level: int) -> list[Room]:
    """List all rooms of a given floor"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    return list(floor.rooms.values())


@router.get("/rooms/{room_id}", tags=["Rooms"])
async def retrieve_room(building_id: UUID, level: int, room_id: int) -> Room:
    """Retrieve room of a given floor"""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    room = get_room(floor, room_id)
    return room


@router.get(
    "/adjacent-without-door",
    tags=["Rooms"],
)
async def list_adjacents_without_door(building_id: UUID, level: int) -> list[RoomPair]:
    """List pairs of adjacent rooms that have no door between them."""
    building = get_active_building(buildings, building_id)
    floor = get_floor(building, level)
    return floor.adjacent_without_door()


@router.get(
    "/rooms/{room_id}/adjacent_rooms",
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
