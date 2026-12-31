from datetime import UTC, datetime
from uuid import UUID

from fastapi import FastAPI, HTTPException

from app.models import Building, BuildingCreate, BuildingUpdate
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
