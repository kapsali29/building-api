from datetime import UTC, datetime
from uuid import UUID

from fastapi import FastAPI, HTTPException

from app.models import Building, BuildingCreate, BuildingUpdate, DoorCreate, Floor, Room
from app.storage import load_buildings, save_buildings

app = FastAPI(title="Building Management API")

buildings = load_buildings()


def get_active_building(building_id: UUID) -> Building:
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


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "up"}


@app.post("/buildings", status_code=201, tags=["buildings"])
async def create_building(data: BuildingCreate) -> Building:
    building = Building(name=data.name, floors=data.floors)
    buildings[building.id] = building
    save_buildings(buildings)
    return building


@app.get("/buildings", tags=["buildings"])
async def list_buildings() -> list[Building]:
    return [building for building in buildings.values() if building.archived_at is None]


@app.get("/buildings/{building_id}", tags=["buildings"])
async def retrieve_building(building_id: UUID) -> Building:
    building = buildings.get(building_id)
    if building is None or building.archived_at is not None:
        raise HTTPException(404, "Building not found")
    return building


@app.patch("/buildings/{building_id}/archive", tags=["buildings"])
async def archive_building(building_id: UUID) -> Building:
    building = get_active_building(building_id)
    building.archived_at = datetime.now(UTC)
    building.is_archived = True
    save_buildings(buildings)
    return building


@app.patch("/buildings/{building_id}", tags=["buildings"])
async def update_building(building_id: UUID, data: BuildingUpdate) -> Building:
    building = get_active_building(building_id)
    building.name = data.name
    save_buildings(buildings)
    return building


@app.get("/buildings/{building_id}/floors", tags=["floors"])
async def list_floors(building_id: UUID) -> list[Floor]:
    building = get_active_building(building_id)
    return building.floors


@app.get("/buildings/{building_id}/floors/{level}/rooms", tags=["rooms"])
async def list_floor_rooms(building_id: UUID, level: int) -> list[Room]:
    building = get_active_building(building_id)
    floor = get_floor(building, level)
    return list(floor.rooms.values())


@app.get("/buildings/{building_id}/floors/{level}/rooms/{room_id}", tags=["rooms"])
async def get_floor_room(building_id: UUID, level: int, room_id: int) -> Room:
    building = get_active_building(building_id)
    floor = get_floor(building, level)
    room = get_room(floor, room_id)
    return room


@app.post(
    "/buildings/{building_id}/floors/{level}/doors", status_code=201, tags=["doors"]
)
async def add_door(building_id: UUID, level: int, data: DoorCreate):
    building = get_active_building(building_id)
    floor = get_floor(building, level)

    if not floor.has_rooms(data.room_a, data.room_b):
        raise HTTPException(404, "Room not found on this floor")

    if data.room_a not in floor.rooms[data.room_b].adjacent_rooms:
        raise HTTPException(409, "Rooms are not adjacent")

    door_ids = building.get_floor_door_ids()

    # # 5. Φτιάξε την πόρτα και αποθήκευσέ την
    # door_ids = [door_id for f in building.floors for door_id in f.doors]
    # door = Door(
    #     id=max(door_ids, default=0) + 1,
    #     connects_rooms=[data.room_a, data.room_b],
    # )
    # floor.doors[door.id] = door
    # save_buildings(buildings)
    return door_ids
