from uuid import UUID

from fastapi import HTTPException

from app.models import Building, Floor, Room
from app.storage import load_buildings

buildings = load_buildings()


def get_active_building(buildings: dict[UUID, Building], building_id: UUID) -> Building:
    building = buildings.get(building_id)
    if building is None:
        raise HTTPException(404, "Building not found")
    if building.archived_at is not None and building.is_archived is True:
        raise HTTPException(
            409,
            f"Building {building.id} is already archived at {building.archived_at}",
        )
    return building


def get_floor(building: Building, level: int) -> Floor:
    floor = next((f for f in building.floors if f.level == level), None)
    if floor is None:
        raise HTTPException(404, "Floor not found")
    return floor


def get_room(floor: Floor, room_id: int) -> Room:
    rooms = list(floor.rooms.values())
    room = next((room for room in rooms if room.id == room_id), None)
    if room is None:
        raise HTTPException(404, "Room not found")
    return room
