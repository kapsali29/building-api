from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.models import Building, BuildingCreate, BuildingUpdate, Floor
from app.storage import save_buildings
from app.utils import buildings, get_active_building

router = APIRouter(prefix="/buildings", tags=["Buildings"])


@router.post("", status_code=201, tags=["Buildings"])
async def create_building(data: BuildingCreate) -> Building:
    """Create Buildings"""
    building = Building(name=data.name, floors=data.floors)
    buildings[building.id] = building
    save_buildings(buildings)
    return building


@router.get("", tags=["Buildings"])
async def list_buildings() -> list[Building]:
    """List all stored Buildings"""
    return [building for building in buildings.values() if building.archived_at is None]


@router.get("/{building_id}", tags=["Buildings"])
async def retrieve_building(building_id: UUID) -> Building:
    """Retrieve a specific building stored in our in memory database"""
    building = buildings.get(building_id)
    if building is None or building.archived_at is not None:
        raise HTTPException(404, "Building not found")
    return building


@router.patch("/{building_id}/archive", tags=["Buildings"])
async def archive_building(building_id: UUID) -> Building:
    """Archive a building"""
    building = get_active_building(buildings, building_id)
    building.archived_at = datetime.now(UTC)
    building.is_archived = True
    save_buildings(buildings)
    return building


@router.patch("/{building_id}", tags=["Buildings"])
async def update_building(building_id: UUID, data: BuildingUpdate) -> Building:
    """Update building name"""
    building = get_active_building(buildings, building_id)
    building.name = data.name
    save_buildings(buildings)
    return building


@router.get("/{building_id}/floors", tags=["Floors"])
async def list_building_floors(building_id: UUID) -> list[Floor]:
    """List Building Floors"""
    building = get_active_building(buildings, building_id)
    return building.floors
